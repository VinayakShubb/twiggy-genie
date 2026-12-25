"""Graph steps for changing dishes that are already in the cart."""

from typing import Any

from langgraph.runtime import Runtime

from app.agent.decide import find_matching_dishes
from app.agent.dish_names import find_dish_names
from app.agent.state import ChatContext, ChatState, Intent
from app.services.refusals import get_dish_type
from app.services.search_text import get_words

CHANGE_WORDS = {"less_spicy": "less spicy", "spicier": "spicier", "cheaper": "cheaper"}
EMPTY_CART_QUESTIONS = {
    "change_quantity": "Your cart is empty, so I'm not sure what to change. Which dish would you like, and how many?",
    "remove": "Your cart is already empty. What would you like to eat?",
    "swap": "Your cart is empty, so there is nothing to swap. What would you like to eat?",
}


def ask(question: str) -> ChatState:
    """End the turn with a question."""
    return {"notes": [question], "next_step": "reply", "asked_question": True}


def find_one_line(intent: Intent, items: list[dict[str, Any]]) -> dict[str, Any] | str:
    """The cart line the user means, or a question if that is not clear."""
    if not items:
        return EMPTY_CART_QUESTIONS[intent.action]
    matches = find_matching_dishes(intent.refers_to_item, items)
    if not matches and intent.refers_to_item and has_dish_words(intent.refers_to_item):
        names = ", ".join(item["name"] for item in items)
        return f"I don't see {intent.refers_to_item} in your cart. You have: {names}. Which one do you mean?"
    matches = matches or items
    if len(matches) > 1:
        choices = " or ".join(f"the {item['name']} for ₹{item['price']}" for item in matches)
        return f"Which one do you mean: {choices}?"
    return matches[0]


def has_dish_words(text: str) -> bool:
    """Whether the words name a dish, unlike "it" or "that one"."""
    return bool(get_words(text) - {"it", "that", "this", "them", "one", "the", "dish", "item", "order"})


async def change_cart(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Change how many, or remove a dish, then preview again."""
    intent = Intent.model_validate(state["intent"])
    call_tool = runtime.context.call_tool
    line = find_one_line(intent, (await call_tool("view_cart"))["cart"]["items"])
    if isinstance(line, str):
        return ask(line)
    if intent.action == "change_quantity" and intent.quantity is None:
        return ask(f"How many {line['name']} would you like?")

    if intent.action == "remove" or intent.quantity == 0:
        result = await call_tool("remove_from_cart", dish_id=line["dish_id"])
        note = f"I removed {line['name']}."
    else:
        result = await call_tool("update_cart_item", dish_id=line["dish_id"], quantity=intent.quantity)
        note = f"Done, that's {intent.quantity} x {line['name']} now."
    if not result["ok"]:
        return {"notes": [result["error"]["message"]], "next_step": "reply"}
    if not result["cart"]["items"]:
        return {"notes": [f"{note} Your cart is empty now. What would you like instead?"], "next_step": "reply"}
    return {"notes": [note], "next_step": "preview"}


def is_wanted(dish: dict[str, Any], old_dish: dict[str, Any], intent: Intent) -> bool:
    """Whether a dish has the change the user asked for."""
    if intent.change_wanted == "less_spicy":
        return dish["spice_level"] < old_dish["spice_level"]
    if intent.change_wanted == "spicier":
        return dish["spice_level"] > old_dish["spice_level"]
    if intent.change_wanted == "cheaper":
        return dish["price"] < old_dish["price"]
    wanted = get_words(intent.search_text or "")
    if find_dish_names(intent.search_text or ""):
        # They named the dish, so one shared word such as "masala" is not enough.
        return wanted <= get_words(dish["name"])
    return bool(wanted & get_words(dish["name"]))


def is_safe(dish: dict[str, Any], state: ChatState) -> bool:
    """Check the saved profile and the limits from this chat. The server checks again on adding."""
    diet = state.get("stated_diet")
    return (
        dish["allowed_for_you"]
        and not set(dish["allergens"]) & set(state.get("stated_allergens", []))
        and (diet not in {"veg", "jain"} or dish["veg_type"] == "veg")
        and (diet != "eggetarian" or dish["veg_type"] != "nonveg")
        and (diet != "jain" or dish["jain_friendly"])
    )


def rank_replacements(
    menu: list[dict[str, Any]], old_dish: dict[str, Any], intent: Intent, state: ChatState
) -> list[dict[str, Any]]:
    """Safe dishes with the wanted change, the same kind of dish first.

    A one-level change in spice is hard to taste, so the biggest change wins, then a similar price.
    """
    old_type = get_dish_type(old_dish["name"])
    spice_direction = {"less_spicy": 1, "spicier": -1}.get(intent.change_wanted or "", 0)
    options = [
        dish
        for dish in menu
        if dish["id"] != old_dish["id"] and is_safe(dish, state) and is_wanted(dish, old_dish, intent)
    ]
    return sorted(
        options,
        key=lambda dish: (
            get_dish_type(dish["name"]) != old_type,
            spice_direction * dish["spice_level"],
            abs(dish["price"] - old_dish["price"]),
            -dish["rating"],
        ),
    )


async def swap(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Replace a dish with another from the same restaurant, then preview again."""
    intent = Intent.model_validate(state["intent"])
    call_tool = runtime.context.call_tool
    cart = (await call_tool("view_cart"))["cart"]
    line = find_one_line(intent, cart["items"])
    if isinstance(line, str):
        return ask(line)
    if not intent.change_wanted and not intent.search_text:
        return ask(f"What would you like instead of {line['name']}?")

    menu = (await call_tool("get_menu", restaurant_id=cart["restaurant_id"]))["dishes"]
    old_dish = next(dish for dish in menu if dish["id"] == line["dish_id"])
    options = rank_replacements(menu, old_dish, intent, state)
    if not options and len(cart["items"]) == 1 and find_dish_names(intent.search_text or ""):
        # This kitchen doesn't make it, so look everywhere. The new dish replaces the old one.
        new_request = Intent(action="find_food", search_text=intent.search_text, quantity=line["quantity"])
        return {"intent": new_request.model_dump(), "next_step": "find"}
    if not options:
        wanted = CHANGE_WORDS.get(intent.change_wanted, intent.search_text)
        note = f"I couldn't find a safe swap that is {wanted} at {cart['restaurant_name']}, so your cart is unchanged."
        return {"notes": [note], "next_step": "reply"}

    new_dish = options[0]
    # Add first and remove second. If adding fails, the user still has the old dish.
    result = await call_tool(
        "add_to_cart",
        dish_id=new_dish["id"],
        quantity=line["quantity"],
        exclude_allergens=state.get("stated_allergens"),
        extra_diet=state.get("stated_diet"),
    )
    if not result["ok"]:
        return {"notes": [result["error"]["message"]], "next_step": "reply"}
    await call_tool("remove_from_cart", dish_id=old_dish["id"])
    note = (
        f"I swapped {old_dish['name']} (spice {old_dish['spice_level']}, ₹{old_dish['price']}) "
        f"for {new_dish['name']} (spice {new_dish['spice_level']}, ₹{new_dish['price']})."
    )
    if new_dish["name"].partition(" (")[0] == old_dish["name"].partition(" (")[0]:
        # "I swapped X for X" sounds like a mistake.
        note = (
            f"Same dish, different version: {new_dish['name']} has spice level {new_dish['spice_level']} "
            f"instead of {old_dish['spice_level']}, at ₹{new_dish['price']}."
        )
    is_suggestion = state.get("suggested_dish_id") == old_dish["id"]
    return {
        "notes": [note],
        "suggested_dish_id": new_dish["id"] if is_suggestion else state.get("suggested_dish_id"),
        "next_step": "preview",
    }
