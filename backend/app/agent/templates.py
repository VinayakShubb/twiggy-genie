"""Sentences about money and orders. They are filled in by code, so a model can't change a number."""

import re
from typing import Any

from app.agent.dish_names import find_dish_names
from app.schemas import OrderLine
from app.services.search_text import ALLERGEN_WORDS, get_words


def describe_items(lines: list[OrderLine]) -> str:
    """List the dishes, such as "2 x Masala Dosa, 1 x Idli Sambar"."""
    return ", ".join(f"{line.quantity} x {line.name}" for line in lines)


def build_confirm_prompt(
    restaurant_name: str, lines: list[OrderLine], total: int, eta_minutes: int, address: str, warnings: list[str]
) -> str:
    """The question a user must answer with yes before an order is placed."""
    sentences = [
        f"Your order from {restaurant_name}: {describe_items(lines)}.",
        f"Total ₹{total}, arriving in about {eta_minutes} min to {address}.",
        *warnings,
        "Shall I place it?",
    ]
    return " ".join(sentences)


def build_second_confirm_message(total: int, item_count: int, limit: int) -> str:
    """The extra question for a large order."""
    return (
        f"This order is ₹{total} for {item_count} items, which is over ₹{limit}. "
        "Ask the user to say yes a second time before placing it."
    )


STATUS_SENTENCES = {
    "PLACED": "Your order from {restaurant} is placed and waiting for the restaurant to accept it.",
    "ACCEPTED": "{restaurant} has accepted your order.",
    "PREPARING": "{restaurant} is preparing your food.",
    "OUT_FOR_DELIVERY": "Your order from {restaurant} is on the way.",
    "DELIVERED": "Your order from {restaurant} was delivered. Enjoy your meal!",
    "CANCELLED": "Your order from {restaurant} was cancelled.",
}


def describe_dish(dish: dict[str, Any]) -> str:
    """One line about a dish in search results."""
    arrival = f", about {dish['eta_minutes']} min" if dish["eta_minutes"] else ""
    return f"{dish['name']} from {dish['restaurant_name']}, ₹{dish['price']}, rated {dish['rating']}{arrival}"


def describe_allergens(dish: dict[str, Any]) -> str:
    """The allergens the restaurant lists for a dish. Never let a model answer this."""
    listed = ", ".join(allergen.replace("_", " ") for allergen in dish["allergens"]) or "no allergens"
    return f"The restaurant lists {listed} in {dish['name']}."


ALLERGEN_NAMES = {"peanut": "peanuts", "tree_nut": "tree nuts", "egg": "eggs"}


def name_allergens(allergens: set[str]) -> str:
    """The way people say them, such as "peanuts and dairy"."""
    return " and ".join(ALLERGEN_NAMES.get(allergen, allergen) for allergen in sorted(allergens))


def build_noted_note(allergens: set[str], diet: str | None) -> str:
    """Tell the user that a new allergy or diet counts from now on."""
    rules = [f"leave out {name_allergens(allergens)}"] if allergens else []
    if diet:
        rules.append(f"keep it {diet}")
    return f"Got it, I'll {' and '.join(rules)} for this chat."


def explain_avoided(allergens: set[str], profile_allergens: set[str]) -> str:
    """Say where the rule comes from: the saved allergies, or something the user said in this chat."""
    if allergens <= profile_allergens:
        return f"You're allergic to {name_allergens(allergens)}"
    return f"You told me to avoid {name_allergens(allergens)}"


def build_no_allergen_note(allergens: set[str], profile_allergens: set[str], dish_name: str) -> str:
    """The user asked for a safe dish with something they must avoid, so say that it comes without."""
    return f"{explain_avoided(allergens, profile_allergens)}, so I picked {dish_name} without {name_allergens(allergens)}."


def build_only_without_note(allergens: set[str], profile_allergens: set[str]) -> str:
    """The user asked for something they must avoid, so say why the suggestions are different."""
    return f"{explain_avoided(allergens, profile_allergens)}, so I'll only show dishes without {name_allergens(allergens)}."


def build_blocked_note(search_text: str | None, filtered_note: str, avoided: set[str], profile_allergens: set[str]) -> str:
    """Why the dish the user asked for is not offered. The reasons come from the search, never from a model."""
    reasons = re.findall(r"\d+ (contain [a-z_ ]+|don't fit [a-z ]+)", filtered_note)
    listed = " ".join(reasons).replace("_", " ")
    found = {allergen for allergen in avoided if re.search(rf"\b{allergen.replace('_', ' ')}\b", listed)}
    if found:
        wanted_words = get_words(search_text or "")
        is_allergen_itself = bool(wanted_words) and wanted_words <= ALLERGEN_WORDS.keys()
        dish = f"anything with {name_allergens(found)}" if is_allergen_itself or not search_text else search_text
        because = "" if is_allergen_itself else f" The ones near you contain {name_allergens(found)}."
        return f"{explain_avoided(found, profile_allergens)}, so I can't order {dish} for you.{because}"
    why = f"the ones near you {' or '.join(reasons)}" if reasons else "it isn't suitable for you"
    return f"I've left out {search_text or 'that one'}, because {why}."


def build_late_note(city: str) -> str:
    """Be honest when the user wants a place that is open, and none is inside its usual hours."""
    return f"It's past the usual hours of every {city} kitchen that fits, but these are still taking orders on Twiggy."


def build_already_in_cart_note(items: list[dict[str, Any]]) -> str:
    """Point out dishes from earlier, so the total is no surprise."""
    names = ", ".join(f"{item['quantity']} x {item['name']}" for item in items)
    return f"Your cart already had {names}, so the total includes that too. Tell me if you want it removed."


def build_already_added_note(item: dict[str, Any]) -> str:
    """The dish is there already, so nothing was added."""
    return f"{item['name']} is already in your cart ({item['quantity']}). Say \"one more {item['name']}\" to add another."


def build_not_sold_here_note(wanted: str, restaurant_name: str, is_sold_elsewhere: bool) -> str:
    """Why a dish or a wish can't join this order."""
    if find_dish_names(wanted):
        missing = wanted.title()
    elif wanted.startswith("something"):
        missing = wanted.replace("something", "anything", 1)
    else:
        missing = f"any {wanted}"
    ending = "but these places do." if is_sold_elsewhere else "and I couldn't find it anywhere else for you."
    return f"{restaurant_name} doesn't have {missing}, {ending}"


SECOND_ORDER_NOTE = "That would be a second delivery, so let's place this order first and then do that one."
SAVED_FOR_SECOND_ORDER_NOTE = "Good choice! I'll start that as your second order as soon as this one is placed."


def build_ideas_note(restaurant_name: str) -> str:
    """Introduce ideas for the order in the cart."""
    return f"Here are some ideas from {restaurant_name}. I haven't added any of them yet."


def build_missing_note(dish_name: str, city: str) -> str:
    """Be honest that nobody in the city sells a dish."""
    dish_name = re.sub(r"^(?:the |a |an )?(?:cheapest |best )?", "", dish_name)
    return f"There's no {dish_name} on Twiggy in {city} yet."


def build_options(dishes: list[dict[str, Any]]) -> str:
    """A numbered list, so the user can say "the second one"."""
    return "\n".join(f"{number}. {describe_dish(dish)}" for number, dish in enumerate(dishes, start=1))


def build_pick_note(dish: dict[str, Any]) -> str:
    """Why this dish was picked, using only real data."""
    arrival = f" and can arrive in about {dish['eta_minutes']} min" if dish["eta_minutes"] else ""
    return f"I picked {dish['name']} from {dish['restaurant_name']}. It is rated {dish['rating']}{arrival}."


def build_usual_note(dish: dict[str, Any]) -> str:
    """Why Genie calls this the usual."""
    times = dish["times_ordered"]
    history = "last time" if times == 1 else f"{times} times"
    return f"Your usual, coming up! You ordered {dish['name']} from {dish['restaurant_name']} {history}."


def build_status_reply(order: dict[str, Any]) -> str:
    """Where an order is right now."""
    sentence = STATUS_SENTENCES[order["status"]].format(restaurant=order["restaurant_name"])
    if order["eta_remaining_minutes"]:
        sentence += f" It should arrive in about {order['eta_remaining_minutes']} min."
    return sentence


def build_placed_reply(order: dict[str, Any]) -> str:
    """Sent after an order is placed."""
    return (
        f"Order placed! {order['restaurant_name']} has your order for ₹{order['total']}. "
        f"It should arrive in about {order['eta_minutes']} min at {order['deliver_to']}. "
        "You can cancel until the kitchen starts cooking."
    )


def build_second_yes_question(total: int) -> str:
    """The second question for a large order."""
    return f"That's ₹{total}, which is a large order. Should I really place it? Say yes again to confirm."


def build_over_budget_reply(total: int, max_total: int) -> str:
    """Sent when the total is more than the user asked for."""
    return (
        f"That comes to ₹{total}, which is ₹{total - max_total} over your limit of ₹{max_total}, "
        "so I haven't asked to place it. Would you like fewer portions or something cheaper?"
    )
