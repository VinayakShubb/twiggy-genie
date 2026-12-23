"""What Genie remembers during a chat, and the form the model fills for each message."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal, TypedDict

from pydantic import BaseModel, Field

from app.agent.mcp_client import ToolCaller
from app.schemas import Allergen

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
    "smalltalk",
    "other",
]


class Intent(BaseModel):
    """What the user wants, as a form. The model fills it and code acts on it."""

    action: Action = Field(description="add = one more dish for the cart. swap = replace a dish in the cart.")
    just_browsing: bool = Field(default=False, description="True only for 'show me', 'what do you have' and similar")
    search_text: str | None = Field(default=None, max_length=200, description="Food words, including light, veg or dessert")
    restaurant_name: str | None = Field(default=None, max_length=80)
    max_total: int | None = Field(default=None, gt=0, description="Budget in rupees")
    max_eta_minutes: int | None = Field(default=None, gt=0)
    spice: Literal["mild", "medium", "spicy"] | None = None
    quantity: int | None = Field(default=None, ge=0, le=1000)
    is_large_group: bool = Field(default=False, description="Food for an office or party with no number given")
    refers_to_item: str | None = Field(
        default=None, max_length=80, description="A dish already shown or in the cart: 'the paneer', 'the second one'"
    )
    change_wanted: Literal["less_spicy", "spicier", "cheaper"] | None = Field(default=None, description="For swap")
    stated_diet: Literal["eggetarian", "veg", "jain"] | None = None
    stated_allergens: list[Allergen] = []
    reply: str | None = Field(default=None, max_length=300, description="For smalltalk and other: one short sentence")


Stage = Literal["chatting", "waiting_for_order_yes", "waiting_for_action_yes", "waiting_for_choice"]


class ChatState(TypedDict, total=False):
    """Everything saved between messages. Login tokens never belong here."""

    # The current turn. Reset by the listen step.
    message: str
    next_step: str
    intent: dict[str, Any] | None
    search_result: dict[str, Any] | None
    notes: list[str]

    # The whole chat.
    history: list[dict[str, str]]
    stage: Stage
    confirmation: dict[str, Any] | None
    pending_action: dict[str, Any] | None
    stated_allergens: list[str]
    stated_diet: str | None
    last_shown_dishes: list[dict[str, Any]]
    # A dish Genie picked that the user has not agreed to yet. A new request replaces it.
    suggested_dish_id: str | None
    asked_question: bool
    # The request behind that question, so a bare "10" can complete it.
    unanswered_intent: dict[str, Any] | None


@dataclass
class ChatContext:
    """Tools for one turn. LangGraph does not save this, so the user's token stays out of the database."""

    call_tool: ToolCaller
    emit: Callable[[str, dict[str, Any]], None]
