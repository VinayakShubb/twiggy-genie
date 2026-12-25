"""The graph step for named dishes: "add pav bhaji and rasmalai" or "2 dosas and an idli". No model is used here.

One order comes from one restaurant. So this adds every dish that restaurant sells, and explains the others.
"""

import re
from collections import Counter
from typing import Any

from langgraph.runtime import Runtime

from app.agent import templates
from app.agent.state import ChatContext, ChatState, Intent, WantedDish
from app.agent.steps_cart import is_safe
from app.agent.steps_choose import drop_old_suggestion
from app.agent.steps_food import get_wanted_dishes, search
from app.services.search_text import get_words

ASKS_FOR_MORE = re.compile(r"\b(more|another|extra|again|aur ek)\b")


async def find_best_restaurant(
    state: ChatState, runtime: Runtime[ChatContext], wanted: list[WantedDish]
) -> str | None:
    """The restaurant that sells the most of these dishes. The search already sorts the better ones first."""
    sellers: Counter[str] = Counter()
    for dish in wanted:
        result = await search(state, runtime, dish.name, state["intent"]["restaurant_name"], limit=10)
        sellers.update(restaurant["id"] for restaurant in result.get("restaurants", []))
    return sellers.most_common(1)[0][0] if sellers else None


def find_on_menu(wanted: WantedDish, menu: list[dict[str, Any]], state: ChatState) -> dict[str, Any] | None:
    """The best-rated dish with this name. A safe one comes first."""
    matches = [dish for dish in menu if get_words(wanted.name) <= get_words(dish["name"])]
    return min(matches, key=lambda dish: (not is_safe(dish, state), -dish["rating"]), default=None)


async def explain_missing(
    state: ChatState, runtime: Runtime[ChatContext], wanted: WantedDish, restaurant_name: str
) -> str:
    """Say that this restaurant doesn't sell the dish, and who does."""
    result = await search(state, runtime, wanted.name, None)
    sellers = [restaurant["name"] for restaurant in result.get("restaurants", [])]
    return templates.build_not_sold_here_note(wanted.name, restaurant_name, sellers[0] if sellers else None)


async def add_named_dishes(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Add each named dish through the server's safety checks, then show the whole order."""
    call_tool = runtime.context.call_tool
    wanted_dishes = get_wanted_dishes(Intent.model_validate(state["intent"]))
    await drop_old_suggestion(state, runtime)
    cart = (await call_tool("view_cart"))["cart"]
    if not cart["items"] and len(wanted_dishes) == 1:
        # One dish and an empty cart is an ordinary request.
        return {"next_step": "find"}

    restaurant_id = cart["restaurant_id"] if cart["items"] else await find_best_restaurant(state, runtime, wanted_dishes)
    if restaurant_id is None:
        names = " or ".join(dish.name for dish in wanted_dishes)
        return {"notes": [f"I couldn't find {names} for you. What else would you like?"], "next_step": "reply"}

    menu = await call_tool("get_menu", restaurant_id=restaurant_id)
    restaurant_name = menu["restaurant"]["name"]
    added: list[str] = []
    problems: list[str] = []
    for wanted in wanted_dishes:
        in_cart = next((item for item in cart["items"] if get_words(wanted.name) <= get_words(item["name"])), None)
        if in_cart and wanted.quantity is None and not ASKS_FOR_MORE.search(state["message"].lower()):
            # Nobody should pay twice because they weren't sure it was added.
            problems.append(templates.build_already_added_note(in_cart))
            continue
        dish = find_on_menu(wanted, menu["dishes"], state)
        if dish is None:
            problems.append(await explain_missing(state, runtime, wanted, restaurant_name))
            continue
        quantity = wanted.quantity or 1
        result = await call_tool(
            "add_to_cart",
            dish_id=in_cart["dish_id"] if in_cart else dish["id"],
            quantity=quantity,
            exclude_allergens=state.get("stated_allergens"),
            extra_diet=state.get("stated_diet"),
        )
        if result["ok"]:
            added.append(f"{quantity} x {in_cart['name'] if in_cart else dish['name']}")
        else:
            problems.append(result["error"]["message"])

    notes = [f"Added {', '.join(added)}."] if added else []
    has_order = bool(added or cart["items"])
    return {
        "notes": [*notes, *problems],
        # The cart is now the user's own choice, so a new request must not replace it.
        "suggested_dish_id": None,
        "next_step": "preview" if has_order else "reply",
    }
