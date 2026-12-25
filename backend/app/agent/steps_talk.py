"""The graph step for questions, such as "is it spicy?" or "why this one?"."""

import json
import re
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.runtime import Runtime

from app.agent import templates
from app.agent.decide import find_matching_dishes
from app.agent.mcp_client import shorten_dishes_for_model
from app.agent.models import AllModelsFailedError, ask_models
from app.agent.prompts import TALK_INSTRUCTIONS, describe_conversation
from app.agent.simple_parse import ASKS_ABOUT_CART, SHOWN_ITEM
from app.agent.state import ChatContext, ChatState
from app.agent.wording import keep_checked_sentences
from app.services.search_text import ALLERGEN_WORDS, get_words

ASKS_FOR_NUMBERS = re.compile(r"\b(price|cost|costs|how much|kitna|rating|rated|how long|how fast)\b")
# "Won't I get my order?" is about what has really happened, so the model never answers it.
ASKS_ABOUT_ORDER = re.compile(
    r"\b(my order|the order|get it|(?:will|won't|wont|do|don't|dont) i get|deliver\w*|arriv\w*|coming|reach\w*"
    r"|open|closed|hours|timings?)\b"
)

ASKS_IF_SAFE = re.compile(r"\bsafe\b")

ANSWER_TOOL = {
    "type": "function",
    "function": {
        "name": "answer",
        "description": "Answer the user.",
        "parameters": {"type": "object", "properties": {"say": {"type": "string"}}, "required": ["say"]},
    },
}


def find_dishes_in_question(state: ChatState) -> list[dict[str, Any]]:
    """The dishes a question is about: the named one, else Genie's pick, else everything just shown."""
    dishes = state.get("discussed_dishes", [])
    position = SHOWN_ITEM.search(state["message"].lower())
    named = find_matching_dishes(state["intent"]["refers_to_item"] or (position and position["item"]), dishes)
    picked = [dish for dish in dishes if dish["id"] == state.get("suggested_dish_id")]
    return named or picked or dishes[:3]


def build_facts(message: str, dishes: list[dict[str, Any]]) -> list[str]:
    """Answers that must be exact, taken straight from the data."""
    text = message.lower()
    if ASKS_IF_SAFE.search(text):
        facts = [templates.describe_allergens(dish) for dish in dishes]
        return [*facts, "I only show dishes that fit your saved diet and allergies."] if facts else []
    if "allerg" in text or get_words(text) & ALLERGEN_WORDS.keys():
        return [templates.describe_allergens(dish) for dish in dishes]
    if ASKS_FOR_NUMBERS.search(text):
        return [f"{templates.describe_dish(dish)}." for dish in dishes]
    return []


async def describe_cart(runtime: Runtime[ChatContext]) -> ChatState:
    """Read the real cart, then show the order again."""
    cart = (await runtime.context.call_tool("view_cart"))["cart"]
    if not cart["items"]:
        return {"notes": ["Your cart is empty. What would you like to eat?"], "next_step": "reply"}
    names = ", ".join(f"{item['quantity']} x {item['name']}" for item in cart["items"])
    return {"notes": [f"Your cart has {names} from {cart['restaurant_name']}."], "next_step": "preview"}


async def answer_question(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Let the model answer in its own words, and add exact facts from the data when the question needs them."""
    if ASKS_ABOUT_CART.search(state["message"].lower()):
        # What is in the cart is a fact, so the model never answers it.
        return await describe_cart(runtime)
    paused = state.get("paused_confirmation")
    if ASKS_ABOUT_ORDER.search(state["message"].lower().replace("’", "'")):
        if paused is None:
            return {"next_step": "track"}
        note = "Not yet, because I haven't placed it. The restaurant gets it once you say yes."
        return ask_for_yes_again([note, *paused["warnings"]], paused)

    dishes = state.get("discussed_dishes", [])
    asked_about = find_dishes_in_question(state)
    facts = build_facts(state["message"], asked_about)
    if facts and ASKS_IF_SAFE.search(state["message"].lower()):
        # A friendly "don't worry" from the model has no place in this answer.
        return ask_for_yes_again(facts, paused) if paused else {"notes": facts, "next_step": "reply"}
    request = (
        f"{describe_conversation(state)}\n"
        f"The question is about: {json.dumps([dish['name'] for dish in asked_about])}\n"
        f"Dishes shown so far: {shorten_dishes_for_model(dishes)}"
    )
    try:
        words = await ask_models(
            "talk",
            [SystemMessage(TALK_INSTRUCTIONS), HumanMessage(request)],
            [ANSWER_TOOL],
            read_answer,
            runtime.context.emit,
            must_use="answer",
        )
    except AllModelsFailedError:
        words = None
        # Without a model the plain facts are still a useful answer.
        facts = facts or [f"{templates.describe_dish(dish)}." for dish in asked_about]
    # While an order waits, the only question may be "Shall I place it?", so a yes can't mean anything else.
    allowed_names = [state["message"], *(dish["name"] for dish in dishes)]
    answer = keep_checked_sentences(words, allowed_names, allow_questions=paused is None)
    notes = [note for note in [answer, *facts] if note] or ["I'm not sure about that one."]
    if paused is None:
        return {"notes": notes, "next_step": "reply"}
    return ask_for_yes_again(notes, paused)


def ask_for_yes_again(notes: list[str], paused: dict[str, Any]) -> ChatState:
    """The cart has not changed, so the same preview can still be placed with a yes."""
    question = f"The total is ₹{paused['total']}. Shall I place it?"
    return {
        "notes": [*notes, question],
        "stage": "waiting_for_order_yes",
        "confirmation": {**paused, "has_first_yes": False},
        "next_step": "reply",
    }


def read_answer(message: AIMessage) -> str:
    """The model's sentence. A missing one raises an error, and the next model is asked."""
    return str(message.tool_calls[0]["args"]["say"])
