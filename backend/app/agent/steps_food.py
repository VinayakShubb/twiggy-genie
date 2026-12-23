"""Graph steps for understanding a message and finding food."""

import json
import re
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.runtime import Runtime

from app.agent import templates
from app.agent.decide import find_matching_dishes, find_picked_position, find_question, has_food_words
from app.agent.mcp_client import shorten_dishes_for_model
from app.agent.models import AllModelsFailedError, ask_models
from app.agent.prompts import CHOOSE_INSTRUCTIONS, DISH_NAMES, UNDERSTAND_INSTRUCTIONS
from app.agent.simple_parse import correct_intent, find_stated_allergens, parse_without_model, read_bare_number
from app.agent.state import ChatContext, ChatState, Intent
from app.agent.steps_order import build_refusal
from app.services.guardrails import DIETS_BY_STRICTNESS

# One more search and one pick. More calls rarely help and use up the free daily limit.
MAX_CHOOSE_CALLS = 2
MAX_OPTIONS_FOR_MODEL = 8
SPICE_LEVELS = {"mild": (0, 1), "medium": (2, 3), "spicy": (3, 5)}
HELP_TEXT = "I can find food, fill your cart, and track or cancel an order. What would you like to eat?"

NEXT_STEP_FOR_ACTION = {
    "change_quantity": "change_cart",
    "remove": "change_cart",
    "swap": "swap",
    "clear_cart": "ask_before_action",
    "cancel_order": "ask_before_action",
    "checkout": "preview",
    "track": "track",
}

CHOOSE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_to_cart",
            "description": "Pick this dish for the user.",
            "parameters": {
                "type": "object",
                "properties": {"dish_id": {"type": "string"}},
                "required": ["dish_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_dishes",
            "description": "Search again with other dish words.",
            "parameters": {"type": "object", "properties": {"words": {"type": "string"}}, "required": ["words"]},
        },
    },
]


def build_conversation(state: ChatState) -> list[BaseMessage]:
    """The instructions, the last few messages and the new one."""
    messages: list[BaseMessage] = [SystemMessage(UNDERSTAND_INSTRUCTIONS)]
    for entry in state.get("history", [])[-4:]:
        messages.append(HumanMessage(entry["text"]) if entry["role"] == "user" else AIMessage(entry["text"]))
    return [*messages, HumanMessage(state["message"])]


def read_intent(message: AIMessage) -> Intent:
    """Check the form the model filled. A wrong form raises an error, and the next model is asked."""
    return Intent.model_validate(message.tool_calls[0]["args"])


async def understand(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Turn the message into a form. If no model can answer, simple rules do it."""
    number = read_bare_number(state["message"])
    if number is not None and state.get("unanswered_intent"):
        intent = {**state["unanswered_intent"], "quantity": number}
        return {"intent": intent, "unanswered_intent": None, "next_step": "decide"}

    picked = find_picked_position(state["message"], state.get("last_shown_dishes", []))
    if picked:
        intent = Intent(action="find_food", refers_to_item=picked)
        return {"intent": intent.model_dump(), "unanswered_intent": None, "next_step": "decide"}

    try:
        intent = await ask_models(
            "understand", build_conversation(state), [Intent], read_intent, runtime.context.emit, must_use="Intent"
        )
    except AllModelsFailedError:
        intent = parse_without_model(state["message"])
        runtime.context.emit("model", {"step": "understand", "name": "simple rules"})

    intent = correct_intent(intent, state["message"])

    # Limits stay for the whole chat and only grow. The rules look for allergies too, in case the model missed one.
    allergens = set(state.get("stated_allergens", [])) | set(intent.stated_allergens)
    allergens |= find_stated_allergens(state["message"])
    diets = [diet for diet in (state.get("stated_diet"), intent.stated_diet) if diet]
    return {
        "intent": intent.model_dump(),
        "unanswered_intent": None,
        "stated_allergens": sorted(allergens),
        "stated_diet": max(diets, key=DIETS_BY_STRICTNESS.index, default=None),
        "next_step": "decide",
    }


async def decide(state: ChatState) -> ChatState:
    """Ask one question or act. The rules are in decide.py."""
    intent = Intent.model_validate(state["intent"])
    if next_step := NEXT_STEP_FOR_ACTION.get(intent.action):
        return {"next_step": next_step, "asked_question": False}
    if intent.action == "reorder_usual":
        note = "I can't repeat old orders yet. Tell me the dish and I'll find it."
        return {"notes": [note], "next_step": "reply", "asked_question": False}
    if intent.action in {"smalltalk", "other"}:
        return {"notes": [get_safe_reply(intent.reply)], "next_step": "reply", "asked_question": False}

    shown_dishes = state.get("last_shown_dishes", [])
    for words in (intent.refers_to_item, intent.search_text):
        if not intent.just_browsing and find_matching_dishes(words, shown_dishes):
            named_intent = {**state["intent"], "refers_to_item": words}
            return {"intent": named_intent, "next_step": "add_shown_dish", "asked_question": False}
    question = find_question(intent, state.get("asked_question", False))
    if question:
        return {
            "notes": [question],
            "next_step": "reply",
            "asked_question": True,
            "unanswered_intent": state["intent"],
        }
    return {"next_step": "find", "asked_question": False}


def get_safe_reply(text: str | None) -> str:
    """Use the model's own words only for small talk, and never when they mention an amount or an order."""
    if not text or re.search(r"[\d₹]|\b(order|placed|deliver|total|free|discount|closed)", text.lower()):
        return HELP_TEXT
    return text


async def search(
    state: ChatState, runtime: Runtime[ChatContext], query: str, restaurant_name: str | None = None
) -> dict[str, Any]:
    """Call our search tool. Code adds every limit, so the model can't forget one."""
    intent = Intent.model_validate(state["intent"])
    spice_min, spice_max = SPICE_LEVELS.get(intent.spice, (None, None))
    return await runtime.context.call_tool(
        "search_restaurants",
        query=f"{restaurant_name or ''} {query}".strip() or None,
        # The budget is for the whole order, so ten portions must each cost a tenth.
        max_price=max(intent.max_total // max(intent.quantity or 1, 1), 1) if intent.max_total else None,
        max_eta_minutes=intent.max_eta_minutes,
        spice_min=spice_min,
        spice_max=spice_max,
        exclude_allergens=state.get("stated_allergens"),
        extra_diet=state.get("stated_diet"),
    )


def list_dishes(result: dict[str, Any]) -> list[dict[str, Any]]:
    """The best dish of each restaurant first, then the second best of each."""
    menus = [restaurant["matching_dishes"] for restaurant in result["restaurants"]]
    dishes = [menu[position] for position in range(2) for menu in menus if len(menu) > position]
    return dishes[:MAX_OPTIONS_FOR_MODEL]


async def find(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Run the first search, then let the model pick, or show a list if nothing should be picked."""
    intent = Intent.model_validate(state["intent"])
    restaurant_name = intent.restaurant_name
    if intent.action == "add" and not restaurant_name:
        # "Add a coke" means from the restaurant already in the cart.
        restaurant_name = (await runtime.context.call_tool("view_cart"))["cart"]["restaurant_name"]

    result = await search(state, runtime, intent.search_text or "", restaurant_name)
    if not result["ok"]:
        return build_refusal([], result["error"], runtime)
    if result["restaurants"]:
        if intent.just_browsing:
            return show_options(["Here is what I found:"], list_dishes(result)[:5], runtime)
        return {"search_result": result, "next_step": "choose"}

    if intent.action == "add" and restaurant_name:
        note = f"I couldn't find that at {restaurant_name} for you, so your cart is unchanged."
        return {"notes": [note], "next_step": "reply"}
    if result["alternatives_kind"] == "blocked":
        reason = result["filtered_note"].partition("matches this request. ")[2]
        note = f"I can't offer that one safely. {reason} These are safe for you:"
        return show_options([note], result["alternatives"], runtime)
    if intent.restaurant_name:
        note = f"I couldn't find {intent.restaurant_name} open near you."
        return show_options([note], result["alternatives"], runtime)
    if not result["alternatives"] or not has_food_words(intent.search_text):
        return show_options([build_nothing_found_note(result)], result["alternatives"], runtime)
    return {"search_result": result, "next_step": "choose"}


def build_nothing_found_note(result: dict[str, Any]) -> str:
    """Say that nothing matched, and introduce the suggestions if there are any."""
    return result["filtered_note"] + (" You could try one of these:" if result["alternatives"] else "")


def show_options(notes: list[str], dishes: list[dict[str, Any]], runtime: Runtime[ChatContext]) -> ChatState:
    """List dishes without adding any, and remember them for "the second one"."""
    if dishes:
        runtime.context.emit("options", {"dishes": dishes})
        notes = [*notes, templates.build_options(dishes), "Which one would you like?"]
    stage = "waiting_for_choice" if dishes else "chatting"
    return {"notes": notes, "last_shown_dishes": dishes, "stage": stage, "next_step": "reply"}


def read_first_tool_call(message: AIMessage) -> dict[str, Any]:
    """The tool the model wants. No tool call raises an error, and the next model is asked."""
    return dict(message.tool_calls[0])


async def let_model_choose(
    state: ChatState, runtime: Runtime[ChatContext], dishes: list[dict[str, Any]], is_exact: bool
) -> dict[str, Any] | None:
    """The tool loop: the model picks a dish or searches again. None means it found nothing or no model answered."""
    known_dishes = {dish["id"]: dish for dish in dishes}
    title = "Dishes that match" if is_exact else "No dish matches exactly. The closest dishes"
    findings = f"{title}: {shorten_dishes_for_model(dishes)}"
    searched_words = {str(state["intent"]["search_text"]).lower()}
    instructions = SystemMessage(CHOOSE_INSTRUCTIONS.format(dish_names=DISH_NAMES))
    for _ in range(MAX_CHOOSE_CALLS):
        request = HumanMessage(f"User's request: {json.dumps(state['message'], ensure_ascii=False)}\n{findings}")
        try:
            call = await ask_models(
                "choose", [instructions, request], CHOOSE_TOOLS, read_first_tool_call, runtime.context.emit
            )
        except AllModelsFailedError:
            return None
        if call["name"] == "add_to_cart":
            # An id we never showed is invented, so it is ignored.
            dish = known_dishes.get(str(call["args"].get("dish_id")))
            if dish:
                return dish
            findings += "\nThat dish_id was not in the results. Use one that is."
            continue
        words = str(call["args"].get("words", ""))[:100]
        if words.lower() in searched_words:
            # Repeating a search can't find anything new.
            return None
        searched_words.add(words.lower())
        result = await search(state, runtime, words)
        found = list_dishes(result) if result["ok"] else []
        known_dishes |= {dish["id"]: dish for dish in found}
        findings += f"\nResults for {json.dumps(words)}: {shorten_dishes_for_model(found)}"
    return None


async def choose(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Let the model pick a dish, then add it."""
    result = state["search_result"]
    is_exact = bool(result["restaurants"])
    dishes = list_dishes(result) if is_exact else result["alternatives"]
    dish = await let_model_choose(state, runtime, dishes, is_exact)
    if dish is None and result["alternatives_kind"] == "popular":
        return show_options([build_nothing_found_note(result)], dishes, runtime)
    notes = []
    if not is_exact:
        notes.append(f"I couldn't find \"{state['intent']['search_text']}\" on a menu near you, so this is the closest.")
    # Without a model the first dish wins. The list is already sorted by rating and delivery time.
    return await add_dish(state, runtime, dish or dishes[0], notes)


async def add_shown_dish(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """The user picked a dish from the last list."""
    matches = find_matching_dishes(state["intent"]["refers_to_item"], state["last_shown_dishes"])
    return await add_dish(state, runtime, matches[0], [])


async def drop_old_suggestion(state: ChatState, runtime: Runtime[ChatContext]) -> None:
    """Empty the cart if it holds only Genie's last suggestion, so a new request replaces it."""
    suggested_dish_id = state.get("suggested_dish_id")
    if not suggested_dish_id or state["intent"]["action"] == "add":
        return
    cart = (await runtime.context.call_tool("view_cart"))["cart"]
    if [item["dish_id"] for item in cart["items"]] == [suggested_dish_id]:
        await runtime.context.call_tool("clear_cart")


async def add_dish(
    state: ChatState, runtime: Runtime[ChatContext], dish: dict[str, Any], notes: list[str]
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
        is_only_dish = len(result["cart"]["items"]) == 1
        return {
            "notes": [*notes, templates.build_pick_note(dish)],
            "suggested_dish_id": dish["id"] if is_only_dish else None,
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
    return build_refusal(notes, result["error"], runtime)
