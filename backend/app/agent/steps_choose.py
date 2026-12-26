"""Graph steps for picking a dish: the model picks or suggests, and code checks and adds."""

import re
from dataclasses import dataclass
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.runtime import Runtime

from app.agent import special_requests, templates
from app.agent.decide import find_matching_dishes
from app.agent.dish_names import DISH_NAMES
from app.agent.mcp_client import shorten_dishes_for_model
from app.agent.models import AllModelsFailedError, ask_models
from app.agent.prompts import ADD_TASK, CHOOSE_INSTRUCTIONS, SUGGEST_TASK, describe_conversation
from app.agent.simple_parse import ONLY_THIS, find_wanted_allergens
from app.agent.state import ChatContext, ChatState
from app.agent.steps_food import list_dishes, search, show_options
from app.agent.steps_order import build_refusal
from app.agent.wording import keep_checked_sentences
from app.services.search_text import get_words

# One more search and one pick. More calls rarely help and use up the free daily limit.
MAX_CHOOSE_CALLS = 2
MAX_SEARCHES_PER_CALL = 3
MAX_SUGGESTIONS = 3

WANTS_CHEAPEST = re.compile(r"\b(?:cheapest|lowest price|sabse sasta)\b")
# "Anything cold" is a wish, not the name of a dish.
IS_A_WISH = re.compile(r"\b(?:something|anything|some|any|kuch)\b", re.IGNORECASE)
DENIES = re.compile(r"\b(?:no|not|\w+n['’]t|sorry|unfortunately)\b", re.IGNORECASE)

SAY = {"type": "string", "description": "What you tell the user, one or two short sentences"}


def build_tool(name: str, description: str, **fields: dict[str, Any]) -> dict[str, Any]:
    """Describe one tool to the model. Every field is required."""
    parameters = {"type": "object", "properties": fields, "required": list(fields)}
    return {"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}


ADD_TOOL = build_tool("add_to_cart", "Propose this dish.", dish_id={"type": "string"}, say=SAY)
SUGGEST_TOOL = build_tool(
    "suggest_dishes",
    "Show 2 or 3 dishes to choose from.",
    missing_dish={"type": "string", "description": "The dish they named that isn't in the results. Empty for a mood"},
    dish_ids={"type": "array", "items": {"type": "string"}},
    say=SAY,
)
SEARCH_TOOL = build_tool("search_dishes", "Look up up to 3 dish names.", names={"type": "array", "items": {"type": "string"}})


@dataclass
class Choice:
    """What the model picked, and its checked words. The words are None if no sentence passed the checks."""

    dishes: list[dict[str, Any]]
    words: str | None
    missing_dish: str


def read_first_tool_call(message: AIMessage) -> dict[str, Any]:
    """The tool the model wants. No tool call raises an error, and the next model is asked."""
    return dict(message.tool_calls[0])


def read_choice(
    call: dict[str, Any], known_dishes: dict[str, dict[str, Any]], message: str, avoided: set[str], is_blocked: bool
) -> Choice | None:
    """Turn a tool call into dishes. An id we never showed is invented, so it is ignored."""
    ids = call["args"].get("dish_ids") or [call["args"].get("dish_id")]
    dishes = [known_dishes[dish_id] for dish_id in dict.fromkeys(map(str, ids)) if dish_id in known_dishes]
    if not dishes:
        return None
    dishes = dishes[:MAX_SUGGESTIONS]
    allowed_names = [message, *(dish["name"] for dish in dishes)]
    missing_dish = str(call["args"].get("missing_dish") or "").strip()
    if IS_A_WISH.search(missing_dish) or not get_words(missing_dish) <= get_words(message):
        # The user never named this dish, so there is nothing to say about it.
        missing_dish = ""
    if any(get_words(missing_dish) <= get_words(dish["name"]) for dish in dishes):
        # "There's no chicken biryani" would be wrong next to a Hyderabadi Chicken Biryani.
        missing_dish = ""
    words = keep_checked_sentences(call["args"].get("say"), allowed_names, avoided=avoided)
    if is_blocked or missing_dish:
        # Code explains why the dish is left out. "We don't serve it" could be a wrong second reason.
        words = " ".join(part for part in re.split(r"(?<=[.!?])\s+", words or "") if not DENIES.search(part)) or None
    return Choice(dishes, words, missing_dish)


async def let_model_choose(
    state: ChatState,
    runtime: Runtime[ChatContext],
    dishes: list[dict[str, Any]],
    pick_tool: dict[str, Any],
    profile: dict[str, Any],
    old_names: set[str],
    avoided: set[str],
    usual_names: list[str],
) -> Choice | None:
    """The tool loop: the model picks from real dishes or searches again. None means no usable answer."""
    known_dishes = {dish["id"]: dish for dish in dishes}
    is_blocked = state["search_result"]["alternatives_kind"] == "blocked"
    title = "Dishes that match" if state["search_result"]["restaurants"] else "No exact match. The closest dishes"
    findings = (
        f"The user is in {profile['city']} and eats {profile['diet']} food.\n{title}: {shorten_dishes_for_model(dishes)}"
    )
    # The weather only helps when the user is still choosing.
    if runtime.context.weather and pick_tool is SUGGEST_TOOL:
        findings += f"\nThe weather there is {runtime.context.weather} right now."
    if usual_names:
        findings += f"\nThey ordered these before: {', '.join(usual_names)}. Use it only if it helps."
    task = ADD_TASK if pick_tool is ADD_TOOL else SUGGEST_TASK
    dish_names = ", ".join(name for name in DISH_NAMES.split(", ") if name not in old_names)
    instructions = SystemMessage(CHOOSE_INSTRUCTIONS.format(task=task, dish_names=dish_names))

    for calls_left in reversed(range(MAX_CHOOSE_CALLS)):
        # The last call can't search, so it must pick.
        tools = [pick_tool, SEARCH_TOOL] if calls_left else [pick_tool]
        request = HumanMessage(f"{describe_conversation(state)}\n{findings}")
        try:
            call = await ask_models(
                "choose", [instructions, request], tools, read_first_tool_call, runtime.context.emit, must_use="any"
            )
        except AllModelsFailedError:
            return None
        if call["name"] != "search_dishes":
            choice = read_choice(call, known_dishes, state["message"], avoided, is_blocked)
            if choice:
                return choice
            findings += "\nThat dish_id was not in the results. Use one that is."
            continue
        for name in list(call["args"].get("names") or [])[:MAX_SEARCHES_PER_CALL]:
            if is_blocked and get_words(str(name)) == get_words(state["intent"]["search_text"] or ""):
                # The first search already showed that this dish isn't suitable for the user.
                continue
            found = await search(state, runtime, str(name)[:100])
            # Two of each are enough to choose from, and short results save tokens.
            new_dishes = drop_old_dishes(list_dishes(found), old_names)[:2] if found["ok"] else []
            known_dishes |= {dish["id"]: dish for dish in new_dishes}
            findings += f"\nMore dishes: {shorten_dishes_for_model(new_dishes)}"
    return None


def get_base_name(dish: dict[str, Any]) -> str:
    """The dish without its version, so "Butter Chicken (Special)" is "Butter Chicken"."""
    return dish["name"].partition(" (")[0]


def find_old_names(state: ChatState) -> set[str]:
    """Dishes Genie already suggested in this chat. One that the user names now is welcome again."""
    said = get_words(state["message"])
    return {name for name in state.get("suggested_names", []) if not get_words(name) <= said}


def drop_old_dishes(dishes: list[dict[str, Any]], old_names: set[str]) -> list[dict[str, Any]]:
    """Leave out dishes that were suggested before."""
    return [dish for dish in dishes if get_base_name(dish) not in old_names]


def find_named_dishes(state: ChatState, dishes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The dishes the user named in full, even if extra words such as "actually" made the search miss them."""
    if state["intent"]["spice"] or state["intent"]["max_eta_minutes"]:
        # The search may have missed them because of these limits, so the user should choose.
        return []
    said = get_words(state["message"])
    return [dish for dish in dishes if get_words(get_base_name(dish)) <= said]


async def explain_missing_dish(
    state: ChatState, runtime: Runtime[ChatContext], dish_name: str, profile: dict[str, Any], avoided: set[str]
) -> str:
    """Check the model's claim that a dish isn't sold here. It may exist and only be unsuitable for this user."""
    found = await runtime.context.call_tool(
        "search_restaurants",
        query=dish_name,
        exclude_allergens=state.get("stated_allergens"),
        extra_diet=state.get("stated_diet"),
    )
    if not found["ok"] or found["restaurants"]:
        return ""
    if found["alternatives_kind"] == "blocked":
        return templates.build_blocked_note(dish_name, found["filtered_note"], avoided, set(profile["allergens"]))
    return templates.build_missing_note(dish_name, profile["city"])


async def choose(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Propose one dish if it is what the user asked for. Otherwise suggest a few and let them choose."""
    result = state["search_result"]
    kind = result["alternatives_kind"]
    named = find_named_dishes(state, result["alternatives"]) if kind == "closest" else []
    is_exact = bool(result["restaurants"] or named)
    dishes = list_dishes(result) or named or result["alternatives"]
    # The user asked for open places. If there are none, they should know that before anything is picked.
    is_late = state.get("wants_open_now", False) and await is_past_all_hours(state, runtime)
    wants_options = not is_exact or state["intent"]["just_browsing"] or is_late
    refused = set(state.get("refused_dishes", []))
    old_names = refused | (find_old_names(state) if wants_options else set())
    if not drop_old_dishes(dishes, refused):
        # Everything found was turned down, so look further down the list, and then at everything else.
        for query in (state["intent"]["search_text"] or "", ""):
            found = await search(state, runtime, query, limit=10)
            if more := drop_old_dishes(list_dishes(found), refused) if found["ok"] else []:
                dishes = more
                break
    dishes = drop_old_dishes(dishes, refused) or dishes
    # If everything was suggested before, the old dishes are better than none.
    dishes = drop_old_dishes(dishes, old_names) or dishes
    if WANTS_CHEAPEST.search(state["message"].lower()):
        dishes = sorted(dishes, key=lambda dish: dish["price"])[:MAX_SUGGESTIONS]
    limits = special_requests.list_limits(state["message"])
    user = await runtime.context.call_tool("get_profile")
    profile, usual_names = user["profile"], [dish["name"] for dish in user["usual_dishes"]]
    allergies = set(profile["allergens"])
    avoided = allergies | set(state.get("stated_allergens", []))
    refused_allergens = find_wanted_allergens(state["message"]) & avoided
    pick_tool = SUGGEST_TOOL if wants_options else ADD_TOOL
    choice = await let_model_choose(state, runtime, dishes, pick_tool, profile, old_names, avoided, usual_names)

    if wants_options:
        # The reason a dish is missing is a fact, so code says it. The model says why its picks are good.
        wanted = state["intent"]["search_text"]
        reason = ""
        if kind == "blocked":
            reason = templates.build_blocked_note(wanted, result["filtered_note"], avoided, allergies)
        elif refused_allergens:
            reason = templates.build_only_without_note(refused_allergens, allergies)
        elif choice and choice.missing_dish:
            reason = await explain_missing_dish(state, runtime, choice.missing_dish, profile, avoided)
        elif not is_exact and wanted and (kind == "popular" or not choice):
            reason = templates.build_missing_note("exact match", profile["city"])
        if is_late:
            reason = f"{templates.build_late_note(profile['city'])} {reason}".strip()
        words = (choice and choice.words) or "These are good picks for you:"
        suggestions = choice.dishes if choice else dishes[:MAX_SUGGESTIONS]
        offer = show_options(state, [" ".join(part for part in (*limits, reason, words) if part)], suggestions, runtime)
        new_names = [get_base_name(dish) for dish in suggestions]
        return {
            **offer,
            "suggested_names": [*state.get("suggested_names", []), *new_names],
            # Saying it once is enough.
            "wants_open_now": state.get("wants_open_now", False) and not is_late,
        }
    # Without a model the first dish wins. The list is already sorted by rating and delivery time.
    dish = choice.dishes[0] if choice else dishes[0]
    others = [other for other in dishes if other["id"] != dish["id"]]
    # With "extra cheese" in the request, the model may promise it. The plain sentence can't.
    words = choice.words if choice and not limits else None
    if limits:
        words = " ".join([*limits, templates.build_pick_note(dish)])
    if refused_allergens:
        note = templates.build_no_allergen_note(refused_allergens, allergies, get_base_name(dish))
        words = f"{note} {words or ''}".strip()
    added = await add_dish(state, runtime, dish, words)
    # An older list has nothing to do with this dish.
    return {**added, "discussed_dishes": [dish, *others], "offered_dishes": []}


async def is_past_all_hours(state: ChatState, runtime: Runtime[ChatContext]) -> bool:
    """Whether no restaurant that fits is inside its usual hours."""
    if state.get("only_open"):
        return False
    if state["search_result"]["restaurants"]:
        # The search for open restaurants came first and found none of these.
        return True
    # The dish itself doesn't exist here, so check whether anything else is open.
    open_places = await search({**state, "only_open": True}, runtime, "")
    return open_places["ok"] and not open_places["restaurants"]


async def add_shown_dish(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """The user picked a dish from the last list. The number of portions they asked for earlier still counts."""
    dish = find_matching_dishes(state["intent"]["refers_to_item"], state["last_shown_dishes"])[0]
    asked_for = state.get("offered_for") or {}
    intent = {**state["intent"]}
    for limit in ("quantity", "max_total"):
        intent[limit] = intent[limit] or asked_for.get(limit)
    if asked_for.get("action") == "add":
        # The list was offered to go with the order, so the dish joins it.
        intent["action"] = "add"
    added = await add_dish({**state, "intent": intent}, runtime, dish, "Great choice!")
    return {**added, "intent": intent, "discussed_dishes": [dish]}


async def order_usual(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """ "My usual" or "my usual from Spice House 12": the dish this user ordered most. It needs a yes like any other."""
    usual_dishes = (await runtime.context.call_tool("get_profile"))["usual_dishes"]
    place = state["intent"]["restaurant_name"]
    matches = [dish for dish in usual_dishes if get_words(place or "") <= get_words(dish["restaurant_name"])]
    if not matches:
        note = f"You haven't ordered from {place} yet" if place and usual_dishes else "You haven't ordered anything yet"
        return {"notes": [f"{note}, so I don't know your usual. What are you in the mood for?"], "next_step": "reply"}
    dish = matches[0]
    added = await add_dish(state, runtime, dish, templates.build_usual_note(dish))
    return {**added, "discussed_dishes": [dish], "offered_dishes": []}


async def drop_old_suggestion(state: ChatState, runtime: Runtime[ChatContext]) -> None:
    """Empty the cart if it holds only Genie's last suggestion, so a new request replaces it."""
    suggested_dish_id = state.get("suggested_dish_id")
    if not suggested_dish_id or state["intent"]["action"] == "add":
        return
    cart = (await runtime.context.call_tool("view_cart"))["cart"]
    if [item["dish_id"] for item in cart["items"]] == [suggested_dish_id]:
        await runtime.context.call_tool("clear_cart")


async def add_dish(
    state: ChatState, runtime: Runtime[ChatContext], dish: dict[str, Any], words: str | None
) -> ChatState:
    """Add the dish through the server's safety checks, then go to the preview."""
    await drop_old_suggestion(state, runtime)
    quantity = state["intent"]["quantity"] or 1
    result = await runtime.context.call_tool(
        "add_to_cart",
        dish_id=dish["id"],
        quantity=quantity,
        exclude_allergens=state.get("stated_allergens"),
        extra_diet=state.get("stated_diet"),
    )
    if result["ok"]:
        others = [item for item in result["cart"]["items"] if item["dish_id"] != dish["id"]]
        notes = [words or templates.build_pick_note(dish)]
        if ONLY_THIS.search(state["message"].lower()):
            # "Only the fruit custard" takes everything else out of the cart.
            for item in others:
                await runtime.context.call_tool("remove_from_cart", dish_id=item["dish_id"])
            await runtime.context.call_tool("update_cart_item", dish_id=dish["id"], quantity=quantity)
            others = []
        is_only_dish = not others
        if others and state["intent"]["action"] != "add":
            # The user may have forgotten these, and would pay for them too.
            notes.append(templates.build_already_in_cart_note(others))
        return {
            "notes": notes,
            "suggested_dish_id": dish["id"] if is_only_dish else None,
            "next_step": "preview",
        }
    is_for_next_order = dish["id"] in [other["id"] for other in state.get("next_order_dishes", [])]
    if result["error"]["code"] == "CART_HAS_OTHER_RESTAURANT" and is_for_next_order:
        return {
            "notes": [templates.SAVED_FOR_SECOND_ORDER_NOTE],
            "next_order_dishes": [{**dish, "wanted": quantity}],
            "next_step": "preview",
        }
    if result["error"]["code"] == "CART_HAS_OTHER_RESTAURANT":
        question = f"{result['error']['message']} Shall I start a new cart with {dish['name']}?"
        action = {"kind": "switch_restaurant", "dish_id": dish["id"], "quantity": quantity}
        return {
            "notes": [question],
            "stage": "waiting_for_action_yes",
            "pending_action": action,
            "next_step": "reply",
        }
    return build_refusal([], result["error"], runtime)
