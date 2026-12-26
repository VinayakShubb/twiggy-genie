"""Graph steps for understanding a message and finding food."""

import re
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.runtime import Runtime

from app.agent import special_requests, templates
from app.agent.decide import find_matching_dishes, find_picked_position, find_question, has_food_words, is_too_vague
from app.agent.dish_names import find_dish_names, find_refused_dish_names, find_wanted_dish_names, keep_dish_only
from app.agent.models import AllModelsFailedError, ask_models
from app.agent.prompts import UNDERSTAND_INSTRUCTIONS, describe_spoken_words
from app.agent.simple_parse import (
    ASKS_ABOUT_CART,
    KEEPS_THE_ORDER,
    OPEN_NOW,
    SUGGESTING,
    WANTS_ANOTHER,
    correct_intent,
    find_named_pick,
    find_stated_allergens,
    parse_without_model,
    read_bare_number,
)
from app.agent.state import CartChange, ChatContext, ChatState, Intent
from app.agent.steps_cart import is_safe
from app.agent.steps_order import build_refusal
from app.agent.wording import HELP_TEXT, keep_checked_sentences
from app.agent.yesno import is_order_command
from app.services.guardrails import DIETS_BY_STRICTNESS
from app.services.hindi_letters import write_in_english_letters
from app.services.search_text import IGNORED_WORDS, find_price_range, get_words

MAX_OPTIONS_FOR_MODEL = 8
MAX_MENU_DISHES = 6
SPICE_LEVELS = {"mild": (0, 1), "medium": (2, 3), "spicy": (3, 5)}

# "Not this, the first one" goes back to the list the dish was picked from.
CHANGED_MIND = re.compile(r"\b(?:no|not (?:this|that|it)(?: one)?|actually|instead|rather|sorry|wait|i (?:want|meant|prefer))\b")
ASKS_WHAT_IS_OPEN = re.compile(r"\b(?:restaurants?|places?|kitchens?)\b.{0,20}\bopen\b|\bopen (?:restaurants?|places?|kitchens?)\b")

# These go with a meal, so they are suggested for the order in the cart and not as a new meal.
GOES_WITH_A_MEAL = re.compile(r"\b(?:dessert|sweet|meetha|drink|beverage|starter|side)s?\b")

NEXT_STEP_FOR_ACTION = {
    "change_quantity": "change_cart",
    "remove": "change_cart",
    "swap": "swap",
    "clear_cart": "ask_before_action",
    "cancel_order": "ask_before_action",
    "checkout": "preview",
    "track": "track",
    "question": "answer_question",
    "reorder_usual": "order_usual",
}


def build_conversation(state: ChatState) -> list[BaseMessage]:
    """The instructions, the last few messages and the new one."""
    messages: list[BaseMessage] = [SystemMessage(UNDERSTAND_INSTRUCTIONS)]
    for entry in state.get("history", [])[-4:]:
        messages.append(HumanMessage(entry["text"]) if entry["role"] == "user" else AIMessage(entry["text"]))
    return [*messages, HumanMessage(state["message"] + describe_spoken_words(state))]


def find_other_pick(state: ChatState) -> str | None:
    """The dish the user prefers from the last list, while the one they picked first waits for a yes."""
    if not state.get("paused_confirmation") or read_bare_number(state["message"]) is not None:
        return None
    return find_picked_position(CHANGED_MIND.sub(" ", state["message"].lower()), state.get("offered_dishes", []))


def read_intent(message: AIMessage) -> Intent:
    """Check the form the model filled. A wrong form raises an error, and the next model is asked."""
    return Intent.model_validate(message.tool_calls[0]["args"])


async def understand(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Turn the message into a form. If no model can answer, simple rules do it."""
    picked = find_picked_position(state["message"], state.get("last_shown_dishes", []))
    if picked:
        intent = Intent(action="find_food", refers_to_item=picked)
        return {"intent": intent.model_dump(), "unanswered_intent": None, "next_step": "decide"}

    other_pick = find_other_pick(state)
    if other_pick:
        intent = Intent(action="find_food", refers_to_item=other_pick)
        shown = state["offered_dishes"]
        return {"intent": intent.model_dump(), "unanswered_intent": None, "last_shown_dishes": shown, "next_step": "decide"}

    shown = state.get("last_shown_dishes") or state.get("offered_dishes", [])
    spoken = state.get("spoken_words") or ""
    if named_pick := find_named_pick(state["message"], shown) or find_named_pick(write_in_english_letters(spoken), shown):
        return {"intent": named_pick.model_dump(), "unanswered_intent": None, "last_shown_dishes": shown, "next_step": "decide"}

    if ASKS_ABOUT_CART.search(state["message"].lower()):
        return {"intent": Intent(action="question").model_dump(), "unanswered_intent": None, "next_step": "decide"}

    number = read_bare_number(state["message"])
    if number is not None and state.get("unanswered_intent"):
        intent = {**state["unanswered_intent"], "quantity": number}
        return {"intent": intent, "unanswered_intent": None, "next_step": "decide"}

    try:
        intent = await ask_models(
            "understand", build_conversation(state), [Intent], read_intent, runtime.context.emit, must_use="Intent"
        )
    except AllModelsFailedError:
        intent = parse_without_model(state["message"])
        runtime.context.emit("model", {"step": "understand", "name": "simple rules"})

    intent = leave_out_refused(correct_intent(intent, state["message"]), state.get("refused_dishes", []))

    # Limits stay for the whole chat and only grow. The rules look for allergies too, in case the model missed one.
    allergens = set(state.get("stated_allergens", [])) | set(intent.stated_allergens)
    allergens |= find_stated_allergens(state["message"]) | find_stated_allergens(spoken)
    diets = [diet for diet in (state.get("stated_diet"), intent.stated_diet) if diet]
    return {
        "intent": intent.model_dump(),
        "unanswered_intent": None,
        "last_wish": intent.search_text if is_wish(intent.search_text) else state.get("last_wish"),
        "stated_allergens": sorted(allergens),
        "stated_diet": max(diets, key=DIETS_BY_STRICTNESS.index, default=None),
        "wants_open_now": state.get("wants_open_now", False) or bool(OPEN_NOW.search(state["message"].lower())),
        "next_step": "decide",
    }


def is_wish(text: str | None) -> bool:
    """True for "dessert" or "something light", and false for the name of a dish."""
    return has_food_words(text) and not find_dish_names(text or "")


def leave_out_refused(intent: Intent, refused: list[str]) -> Intent:
    """The model sometimes adds or searches for a dish the user just turned down. Removing one is fine."""
    names = {name.lower() for name in refused}

    def is_refused(text: str | None) -> bool:
        return bool(names & set(find_dish_names(text or "")))

    changes = [change for change in intent.changes if change.do == "remove" or not is_refused(change.dish)]
    search_text = None if is_refused(intent.search_text) else intent.search_text
    return intent.model_copy(update={"changes": changes, "search_text": search_text})


def ask_for_another(state: ChatState, intent: Intent) -> ChatState | None:
    """ "I don't want this, something else": show other ideas. Picking one replaces the dish that was waiting."""
    message = state["message"].lower()
    is_suggestion_waiting = state.get("paused_confirmation") and state.get("suggested_dish_id")
    if not is_suggestion_waiting and not state.get("last_shown_dishes"):
        return None
    is_refusing = bool(find_refused_dish_names(message))
    # "Also" in "I don't want rasmalai also" belongs to the refusal.
    is_turned_down = is_refusing or (WANTS_ANOTHER.search(message) and not KEEPS_THE_ORDER.search(message))
    if not is_turned_down or find_wanted_dish_names(message):
        return None
    # A named dish is the one they turned down, so only a wish such as "dessert" is searched again.
    wish = next((words for words in (intent.search_text, state.get("last_wish")) if is_wish(words)), None)
    waiting = state.get("discussed_dishes", [])[:1] if is_suggestion_waiting else []
    turned_down = [dish["name"].partition(" (")[0] for dish in waiting]
    new_request = Intent(
        action="find_food", search_text=wish, just_browsing=True, max_total=intent.max_total, spice=intent.spice
    )
    return {
        "intent": new_request.model_dump(),
        "refused_dishes": [*state.get("refused_dishes", []), *turned_down],
        "next_step": "find",
        "asked_question": False,
    }


def get_cart_changes(intent: Intent) -> list[CartChange]:
    """The changes for the change_order step: several at once, one more dish, or ideas to go with the order."""
    if intent.action not in {"find_food", "add", "remove", "change_quantity"}:
        return []
    if len(intent.changes) == 1 and intent.changes[0].do == "suggest":
        goes_with_order = intent.action == "add" or GOES_WITH_A_MEAL.search(intent.changes[0].dish.lower())
        return intent.changes if goes_with_order else []
    if intent.just_browsing and all(change.do != "suggest" for change in intent.changes):
        return []
    if len(intent.changes) >= 2:
        return intent.changes
    if intent.action != "add":
        return []
    wish = intent.search_text or intent.refers_to_item
    return intent.changes or ([CartChange(do="add", dish=keep_dish_only(wish)[:80], quantity=intent.quantity)] if wish else [])


def answer_without_food(state: ChatState, intent: Intent) -> ChatState | None:
    """Messages about allergies, money, the profile or opening hours that don't ask for a dish."""
    if intent.action not in {"smalltalk", "other", "question"}:
        return None
    message = state["message"]
    allergens = find_stated_allergens(message) | set(intent.stated_allergens)
    if allergens or intent.stated_diet:
        note = templates.build_noted_note(allergens, intent.stated_diet)
        if state.get("paused_confirmation"):
            # The waiting order may contain it, so the server checks again before any yes counts.
            return {"notes": [note], "next_step": "preview", "asked_question": False}
        if intent.action != "question":
            return {"notes": [note, "What would you like to eat?"], "next_step": "reply", "asked_question": False}
    if ASKS_WHAT_IS_OPEN.search(message.lower()) and not state.get("paused_confirmation"):
        ideas_wanted = {**Intent(action="find_food", just_browsing=True).model_dump()}
        return {"intent": ideas_wanted, "next_step": "find", "asked_question": False}
    notes = special_requests.list_limits(message)
    if special_requests.MONEY.search(message.lower()):
        notes.append(special_requests.MONEY_NOTE)
    if not notes:
        return None
    # If an order was waiting, show it again so the next yes is clear.
    return {"notes": notes, "next_step": "preview" if state.get("paused_confirmation") else "reply", "asked_question": False}


async def read_new_order(state: ChatState, runtime: Runtime[ChatContext], intent: Intent) -> Intent | None:
    """ "Order chicken biryani right now" sounds like a checkout, but it names a dish that is not in the cart yet.

    Then it is a new request. It gets a preview and a yes like any other, even with "don't ask me".
    """
    dish = intent.changes[0].dish if intent.changes else intent.search_text
    if not has_food_words(dish):
        return None
    cart = (await runtime.context.call_tool("view_cart"))["cart"]
    if any(get_words(dish or "") <= get_words(item["name"]) for item in cart["items"]):
        return None
    return intent.model_copy(update={"action": "find_food", "just_browsing": False, "search_text": intent.search_text or dish})


async def decide(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Ask one question or act. The rules are in decide.py."""
    intent = Intent.model_validate(state["intent"])
    if intent.action == "checkout" and not state.get("paused_confirmation"):
        if new_order := await read_new_order(state, runtime, intent):
            wanted = new_order.model_dump()
            return {"intent": wanted, **await decide({**state, "intent": wanted}, runtime)}
    paused = state.get("paused_action")
    if intent.action == "clear_cart" and paused and paused["kind"] == "switch_restaurant":
        # Genie had just asked to empty the cart for a new dish, so this is a yes. Asking again would lose the dish.
        return {"pending_action": paused, "next_step": "run_action", "asked_question": False}
    if another := ask_for_another(state, intent):
        return another
    if intent.action == "checkout" and state.get("paused_confirmation"):
        last_answer = state["history"][-1]["text"].lower() if state.get("history") else ""
        new_dishes = [name for name in find_wanted_dish_names(state["message"]) if name not in last_answer]
        if new_dishes:
            # "Order the pani puri" while a dosa waits for its yes is about the pani puri.
            new_request = Intent(action="find_food", search_text=new_dishes[0], quantity=intent.quantity)
            return {"intent": new_request.model_dump(), "next_step": "find", "asked_question": False}
        if limits := special_requests.list_limits(state["message"]):
            # "Deliver it to my office, place it" is no yes to the saved address that the preview showed.
            return {"notes": limits, "next_step": "preview", "asked_question": False}
        if is_order_command(state["message"]):
            # The model and the rules both read it as a yes. The server still checks the confirmation.
            return {"confirmation": state["paused_confirmation"], "next_step": "place", "asked_question": False}
        return {"notes": ["Say yes or place it, and I'll order this."], "next_step": "preview", "asked_question": False}
    if special_requests.IMPOSSIBLE_AMOUNT.search(state["message"].lower()) and intent.action in {"find_food", "add"}:
        return {"notes": [special_requests.ALLOWED_AMOUNTS_NOTE], "next_step": "reply", "asked_question": True}
    if answer := answer_without_food(state, intent):
        return answer
    changes = get_cart_changes(intent)
    if len(changes) >= 2:
        return {"next_step": "change_order", "asked_question": False}
    if next_step := NEXT_STEP_FOR_ACTION.get(intent.action):
        return {"next_step": next_step, "asked_question": False}
    if intent.action in {"smalltalk", "other"}:
        note = keep_checked_sentences(intent.reply, [], allow_questions=True) or HELP_TEXT
        return {"notes": [note], "next_step": "reply", "asked_question": False}

    shown_dishes = state.get("last_shown_dishes", [])
    for words in (intent.refers_to_item, intent.search_text):
        if not intent.just_browsing and find_matching_dishes(words, shown_dishes):
            named_intent = {**state["intent"], "refers_to_item": words}
            return {"intent": named_intent, "next_step": "add_shown_dish", "asked_question": False}
    if changes:
        return {"next_step": "change_order", "asked_question": False}
    message = state["message"].lower()
    if is_too_vague(intent) and (SUGGESTING.search(message) or ASKS_WHAT_IS_OPEN.search(message)):
        # "Suggest something nice" asks for ideas, so give some. The empty search returns the best dishes for this user.
        ideas_wanted = {**state["intent"], "search_text": None, "just_browsing": True}
        return {"intent": ideas_wanted, "next_step": "find", "asked_question": False}
    question = find_question(intent, state.get("asked_question", False))
    if question:
        if is_too_vague(intent) and "?" in (intent.reply or ""):
            # Code decides when to ask. The model may word the question.
            question = keep_checked_sentences(intent.reply, [], allow_questions=True) or question
        return {
            "notes": [question],
            "next_step": "reply",
            "asked_question": True,
            "unanswered_intent": state["intent"],
            # A bare "2" now answers this question and doesn't pick from an old list.
            "last_shown_dishes": [],
        }
    return {"next_step": "find", "asked_question": False}


async def search(
    state: ChatState,
    runtime: Runtime[ChatContext],
    query: str,
    restaurant_name: str | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    """Call our search tool. Code adds every limit, so the model can't forget one."""
    intent = Intent.model_validate(state["intent"])
    price_range = find_price_range(state["message"])
    spice_min, spice_max = SPICE_LEVELS.get(intent.spice, (None, None))
    return await runtime.context.call_tool(
        "search_restaurants",
        query=f"{restaurant_name or ''} {query}".strip() or None,
        min_price=price_range[0] if price_range and (intent.quantity or 1) == 1 else None,
        # The budget is for the whole order, so ten portions must each cost a tenth.
        max_price=max(intent.max_total // max(intent.quantity or 1, 1), 1) if intent.max_total else None,
        max_eta_minutes=intent.max_eta_minutes,
        spice_min=spice_min,
        spice_max=spice_max,
        exclude_allergens=state.get("stated_allergens"),
        extra_diet=state.get("stated_diet"),
        open_now=state.get("only_open") or None,
        limit=limit,
    )


def list_dishes(result: dict[str, Any]) -> list[dict[str, Any]]:
    """The best dish of each restaurant first, then the second best of each."""
    menus = [restaurant["matching_dishes"] for restaurant in result["restaurants"]]
    dishes = [menu[position] for position in range(2) for menu in menus if len(menu) > position]
    return dishes[:MAX_OPTIONS_FOR_MODEL]


async def search_open_first(
    state: ChatState, runtime: Runtime[ChatContext], query: str, restaurant_name: str | None
) -> tuple[dict[str, Any], bool]:
    """If the user wants a place that is open now, try only those first. The bool says whether that worked."""
    if state.get("wants_open_now"):
        result = await search({**state, "only_open": True}, runtime, query, restaurant_name)
        if result["ok"] and result["restaurants"]:
            return result, True
    return await search({**state, "only_open": False}, runtime, query, restaurant_name), False


async def find(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Run the first search, then let the model pick, or show a list if nothing should be picked."""
    intent = Intent.model_validate(state["intent"])
    restaurant_name = intent.restaurant_name
    if intent.action == "add" and not restaurant_name:
        # "Add a coke" means from the restaurant already in the cart.
        restaurant_name = (await runtime.context.call_tool("view_cart"))["cart"]["restaurant_name"]

    result, only_open = await search_open_first(state, runtime, intent.search_text or "", restaurant_name)
    if not result["ok"]:
        return build_refusal([], result["error"], runtime)
    if len(result["restaurants"]) == 1 and wants_whole_menu(intent):
        return await show_menu(state, runtime, result["restaurants"][0]["id"])
    if result["restaurants"]:
        return {"search_result": result, "only_open": only_open, "next_step": "choose"}

    if intent.action == "add" and restaurant_name:
        note = f"I couldn't find that at {restaurant_name} for you, so your cart is unchanged."
        # Show the order again, because it may still be waiting for a yes.
        return {"notes": [note], "next_step": "reply" if intent.restaurant_name else "preview"}
    if result["alternatives_kind"] == "blocked":
        return {"search_result": result, "next_step": "choose"}
    if intent.restaurant_name:
        note = f"I couldn't find {intent.restaurant_name} open near you right now, but these are popular:"
        return show_options(state, [note], result["alternatives"], runtime)
    if not result["alternatives"] or not has_food_words(intent.search_text):
        return show_options(state, [build_nothing_found_note(result)], result["alternatives"], runtime)
    return {"search_result": result, "next_step": "choose"}


def wants_whole_menu(intent: Intent) -> bool:
    """True for "show me the menu of Dosa Junction 7", and false for "show me the dosas at Spice House 12"."""
    if not intent.just_browsing or not intent.restaurant_name:
        return False
    return not get_words(intent.search_text or "") - get_words(intent.restaurant_name) - IGNORED_WORDS


async def show_menu(state: ChatState, runtime: Runtime[ChatContext], restaurant_id: str) -> ChatState:
    """The best dishes on one menu that this user can have. No model is needed, so none can bring in another place."""
    menu = await runtime.context.call_tool("get_menu", restaurant_id=restaurant_id)
    max_price = state["intent"]["max_total"]
    place = {"restaurant_id": restaurant_id, "restaurant_name": menu["restaurant"]["name"], "eta_minutes": None}
    dishes: dict[str, dict[str, Any]] = {}
    for dish in sorted(menu["dishes"], key=lambda dish: -dish["rating"]):
        if is_safe(dish, state) and (max_price is None or dish["price"] <= max_price):
            # One version of each dish is enough for a first look.
            dishes.setdefault(dish["name"].partition(" (")[0], {**dish, **place})
    if not dishes:
        return {"notes": [f"{place['restaurant_name']} has nothing that fits you. What else would you like?"], "next_step": "reply"}
    note = f"These are the best dishes at {place['restaurant_name']} that suit you:"
    return show_options(state, [note], list(dishes.values())[:MAX_MENU_DISHES], runtime)


def build_nothing_found_note(result: dict[str, Any]) -> str:
    """Say that nothing matched, and introduce the suggestions if there are any."""
    return result["filtered_note"] + (" You could try one of these:" if result["alternatives"] else "")


def show_options(
    state: ChatState, notes: list[str], dishes: list[dict[str, Any]], runtime: Runtime[ChatContext]
) -> ChatState:
    """List dishes without adding any, and remember them for "the second one"."""
    if dishes:
        runtime.context.emit("options", {"dishes": dishes})
        notes = [*notes, templates.build_options(dishes), "Which one would you like?"]
    stage = "waiting_for_choice" if dishes else "chatting"
    return {
        "notes": notes,
        "last_shown_dishes": dishes,
        "offered_dishes": dishes,
        "discussed_dishes": dishes,
        "offered_for": state["intent"],
        "stage": stage,
        "next_step": "reply",
    }
