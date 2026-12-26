"""What Genie remembers during a chat, and the form the model fills for each message."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal, TypedDict

from pydantic import BaseModel, Field

from app.agent.mcp_client import ToolCaller
from app.schemas import Allergen, Weather

Action = Literal[
    "find_food",
    "add",
    "change_quantity",
    "swap",
    "remove",
    "clear_cart",
    "checkout",
    "track",
    "cancel_order",
    "reorder_usual",
    "question",
    "smalltalk",
    "other",
]


class CartChange(BaseModel):
    """One change to the order. A message can ask for several."""

    do: Literal["add", "remove", "set", "suggest"] = Field(
        description="set = the exact number wanted, as in 'make it 3'. suggest = they want ideas and haven't chosen"
    )
    dish: str = Field(max_length=80, description="A dish name, or a wish such as 'something light'")
    quantity: int | None = Field(default=None, ge=0, le=1000, description="Only if they said a number")


class Intent(BaseModel):
    """What the user wants, as a form. The model fills it and code acts on it."""

    action: Action = Field(description="add = one more dish for the cart. swap = replace a dish in the cart. question = asks about a dish already shown. reorder_usual = 'my usual', 'same as last time'")
    just_browsing: bool = Field(default=False, description="True only for 'show me', 'suggest', 'what do you have' and similar")
    search_text: str | None = Field(default=None, max_length=200, description="Food words, including light, veg or dessert")
    restaurant_name: str | None = Field(default=None, max_length=80)
    changes: list[CartChange] = Field(default=[], max_length=10, description="Every dish to add, remove or set")
    max_total: int | None = Field(default=None, gt=0, description="Budget in rupees")
    max_eta_minutes: int | None = Field(default=None, gt=0)
    spice: Literal["mild", "medium", "spicy"] | None = None
    quantity: int | None = Field(default=None, ge=0, le=1000)
    is_large_group: bool = Field(default=False, description="Food for an office or party with no number given")
    surprise_me: bool = Field(default=False, description="The user lets you decide: 'surprise me', 'anything is fine'")
    refers_to_item: str | None = Field(
        default=None, max_length=80, description="A dish already shown or in the cart: 'the paneer', 'the second one'"
    )
    change_wanted: Literal["less_spicy", "spicier", "cheaper"] | None = Field(default=None, description="For swap")
    stated_diet: Literal["eggetarian", "veg", "jain"] | None = None
    stated_allergens: list[Allergen] = []
    reply: str | None = Field(default=None, max_length=300, description="Your words for smalltalk, other, or a vague request")


Stage = Literal["chatting", "waiting_for_order_yes", "waiting_for_action_yes", "waiting_for_choice"]


class ChatState(TypedDict, total=False):
    """Everything saved between messages. Login tokens never belong here."""

    # The current turn. Reset by the listen step.
    message: str
    # The same message in Hindi letters, if it was spoken or typed in Hindi.
    spoken_words: str | None
    next_step: str
    intent: dict[str, Any] | None
    search_result: dict[str, Any] | None
    notes: list[str]

    # The whole chat.
    history: list[dict[str, str]]
    stage: Stage
    confirmation: dict[str, Any] | None
    # The preview that was waiting when this message came. A question about the food doesn't cancel it.
    # The user asked for places that are open at this hour. Remembered for the whole chat.
    wants_open_now: bool
    # Whether this turn's searches are limited to restaurants inside their usual hours.
    only_open: bool
    paused_confirmation: dict[str, Any] | None
    pending_action: dict[str, Any] | None
    # The action that was waiting when this message came, so "empty it yourself" can still agree to it.
    paused_action: dict[str, Any] | None
    stated_allergens: list[str]
    stated_diet: str | None
    last_shown_dishes: list[dict[str, Any]]
    # The same list, kept after the user picked from it, in case they prefer another one before saying yes.
    offered_dishes: list[dict[str, Any]]
    # Names of dishes Genie already suggested in this chat, so it offers something new next time.
    suggested_names: list[str]
    # What the user asked for when that list was shown, so "ten portions" still counts after they pick.
    offered_for: dict[str, Any] | None
    # Dishes from another restaurant, offered as a second order after this one is placed.
    # Once the user picks one, only that dish is left, with "wanted" as its number of portions.
    next_order_dishes: list[dict[str, Any]]
    # The dishes a question such as "is it spicy?" can be about.
    discussed_dishes: list[dict[str, Any]]
    # A dish Genie picked that the user has not agreed to yet. A new request replaces it.
    suggested_dish_id: str | None
    asked_question: bool
    # The request behind that question, so a bare "10" can complete it.
    unanswered_intent: dict[str, Any] | None
    # The last food the user asked for, so "something else" after a dessert means another dessert.
    last_wish: str | None
    # Dishes the user said they don't want. Genie doesn't suggest them again in this chat.
    refused_dishes: list[str]


@dataclass
class ChatContext:
    """Tools for one turn. LangGraph does not save this, so the user's token stays out of the database."""

    call_tool: ToolCaller
    emit: Callable[[str, dict[str, Any]], None]
    weather: Weather | None = None
