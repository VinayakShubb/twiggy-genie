"""The graph step for changes to the order, such as "remove the dosa, make it 2 idlis and add something sweet".

The model lists the changes. Code finds each dish on the real menu or in the real cart, and makes the change.
One order comes from one restaurant, so a dish from elsewhere is explained and not added.
A suggestion never changes the cart. The user picks from the list first.
Dishes from elsewhere are offered as a second order, which starts when the first one is placed.
"""

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.runtime import Runtime

from app.agent import templates
from app.agent.decide import find_matching_dishes
from app.agent.dish_names import find_dish_names
from app.agent.models import AllModelsFailedError, ask_models
from app.agent.prompts import WISH_INSTRUCTIONS
from app.agent.state import CartChange, ChatContext, ChatState, Intent
from app.agent.steps_cart import has_dish_words, is_safe
from app.agent.steps_choose import MAX_SUGGESTIONS, build_tool, drop_old_suggestion, get_base_name
from app.agent.steps_food import get_cart_changes, list_dishes, search, show_options
from app.agent.steps_order import build_refusal
from app.services.search_text import get_words

ASKS_FOR_MORE = re.compile(r"\b(more|another|extra|again|aur ek)\b")
PICK_TOOL = build_tool("pick_dishes", "Pick from the menu.", dish_ids={"type": "array", "items": {"type": "string"}})
# Remove first, so "remove the dosa and add another dosa" works. Ideas come last, to go with the finished order.
WORK_ORDER = ["remove", "set", "add", "suggest"]


@dataclass
class Order:
    """The cart while the changes are made, and what to tell the user about each one."""

    restaurant_id: str
    restaurant_name: str
    menu: list[dict[str, Any]]
    cart_items: list[dict[str, Any]]
    done: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    ideas: list[dict[str, Any]] = field(default_factory=list)
    from_elsewhere: list[dict[str, Any]] = field(default_factory=list)


async def change_order(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Make every change the user asked for, then show the whole order."""
    call_tool = runtime.context.call_tool
    changes = get_cart_changes(Intent.model_validate(state["intent"]))
    changes.sort(key=lambda change: WORK_ORDER.index(change.do))
    if all(change.do != "suggest" for change in changes):
        await drop_old_suggestion(state, runtime)
    cart = (await call_tool("view_cart"))["cart"]
    if not cart["items"] and len(changes) == 1:
        # One dish and an empty cart is an ordinary request.
        return {"next_step": "find"}
    restaurant_id = cart["restaurant_id"] if cart["items"] else await find_best_restaurant(state, runtime, changes)
    if restaurant_id is None:
        names = " or ".join(change.dish for change in changes)
        return {"notes": [f"I couldn't find {names} for you. What else would you like?"], "next_step": "reply"}

    menu = await call_tool("get_menu", restaurant_id=restaurant_id)
    order = Order(restaurant_id, menu["restaurant"]["name"], menu["dishes"], cart["items"])
    for change in changes:
        if change.do == "add":
            await add(change, order, state, runtime)
        elif change.do == "suggest":
            await suggest(change, order, state, runtime)
        else:
            await set_quantity(change, order, state, runtime)

    notes = [f"{'. '.join(order.done)}."] if order.done else []
    notes += order.problems
    if not order.cart_items:
        # There is no first order to place, so dishes from elsewhere are ordinary choices.
        order.ideas += order.from_elsewhere
        order.from_elsewhere = []
    if order.ideas:
        # Wait for the choice before asking to place the order. The number of portions was for the other dishes.
        offered_for = {**state["intent"], "action": "add", "quantity": None}
        offer = show_options({**state, "intent": offered_for}, notes, order.ideas, runtime)
        return {**offer, "suggested_dish_id": None}
    if order.from_elsewhere:
        runtime.context.emit("options", {"dishes": order.from_elsewhere})
        return {
            "notes": [*notes, templates.build_options(order.from_elsewhere), templates.SECOND_ORDER_NOTE],
            "last_shown_dishes": order.from_elsewhere,
            "next_order_dishes": order.from_elsewhere,
            "offered_for": None,
            "suggested_dish_id": None,
            "next_step": "preview",
        }
    return {
        "notes": notes,
        # The cart is now the user's own choice, so a new request must not replace it.
        "suggested_dish_id": None,
        "next_step": "preview" if order.cart_items else "reply",
    }


async def find_best_restaurant(
    state: ChatState, runtime: Runtime[ChatContext], changes: list[CartChange]
) -> str | None:
    """The restaurant that sells the most of these dishes. The search already sorts the better ones first."""
    sellers: Counter[str] = Counter()
    for change in changes:
        result = await search(state, runtime, change.dish, state["intent"]["restaurant_name"], limit=10)
        sellers.update(restaurant["id"] for restaurant in result.get("restaurants", []))
    return sellers.most_common(1)[0][0] if sellers else None


async def set_quantity(
    change: CartChange, order: Order, state: ChatState, runtime: Runtime[ChatContext]
) -> None:
    """Set a cart line to an exact number, or remove it."""
    named = has_dish_words(change.dish)
    lines = find_matching_dishes(change.dish, order.cart_items) if named else order.cart_items
    if not lines and change.do == "set":
        # "Make it 2 idlis" with no idli in the cart means they want two.
        await add(change, order, state, runtime)
        return
    if len(lines) != 1:
        names = ", ".join(item["name"] for item in order.cart_items)
        reason = f"I don't see {change.dish} in your cart" if not lines else f"I'm not sure which {change.dish} you mean"
        order.problems.append(f"{reason}, so I left that as it is. You have: {names or 'nothing yet'}.")
        return
    line, quantity = lines[0], 0 if change.do == "remove" else change.quantity or 1
    if quantity == 0:
        result = await runtime.context.call_tool("remove_from_cart", dish_id=line["dish_id"])
        note = f"Removed {line['name']}"
    else:
        result = await runtime.context.call_tool("update_cart_item", dish_id=line["dish_id"], quantity=quantity)
        note = f"Changed to {quantity} x {line['name']}"
    save_result(result, note, order)


async def add(change: CartChange, order: Order, state: ChatState, runtime: Runtime[ChatContext]) -> None:
    """Add a dish by name, or pick one for a wish such as "something sweet"."""
    in_cart = next((item for item in order.cart_items if get_words(change.dish) <= get_words(item["name"])), None)
    if in_cart and change.quantity is None and not ASKS_FOR_MORE.search(state["message"].lower()):
        # Nobody should pay twice because they weren't sure it was added.
        order.problems.append(templates.build_already_added_note(in_cart))
        return
    dish_id, name = (in_cart["dish_id"], in_cart["name"]) if in_cart else (None, "")
    if dish_id is None:
        dish = find_on_menu(change.dish, order.menu, state)
        if dish is None and not find_dish_names(change.dish):
            dish = next(iter(await pick_for_wish(change.dish, order, state, runtime)), None)
        if dish is None:
            await look_elsewhere(change.dish, order, state, runtime)
            return
        dish_id, name = dish["id"], dish["name"]
    quantity = change.quantity or 1
    result = await runtime.context.call_tool(
        "add_to_cart",
        dish_id=dish_id,
        quantity=quantity,
        exclude_allergens=state.get("stated_allergens"),
        extra_diet=state.get("stated_diet"),
    )
    save_result(result, f"Added {quantity} x {name}", order)


async def suggest(change: CartChange, order: Order, state: ChatState, runtime: Runtime[ChatContext]) -> None:
    """Collect up to 3 ideas from this restaurant, or from others if it has none. Nothing is added."""
    ideas = await pick_for_wish(change.dish, order, state, runtime)
    if ideas:
        order.problems.append(templates.build_ideas_note(order.restaurant_name))
        order.ideas += ideas
    else:
        await look_elsewhere(change.dish, order, state, runtime)


def save_result(result: dict[str, Any], note: str, order: Order) -> None:
    """Remember the new cart, or why the server refused."""
    if result["ok"]:
        order.cart_items = result["cart"]["items"]
        order.done.append(note)
    else:
        order.problems.append(result["error"]["message"])


def find_on_menu(name: str, menu: list[dict[str, Any]], state: ChatState) -> dict[str, Any] | None:
    """The best-rated dish with this name. A safe one comes first."""
    matches = [dish for dish in menu if get_words(name) <= get_words(dish["name"])]
    return min(matches, key=lambda dish: (not is_safe(dish, state), -dish["rating"]), default=None)


async def pick_for_wish(
    wish: str, order: Order, state: ChatState, runtime: Runtime[ChatContext]
) -> list[dict[str, Any]]:
    """Let the model find dishes that fit "something light" on this menu, best first. Empty means nothing fits."""
    in_cart = {get_base_name(item) for item in order.cart_items}
    # One version of each dish is enough to choose from, and a short list saves tokens.
    choices: dict[str, dict[str, Any]] = {}
    for dish in sorted(order.menu, key=lambda dish: -dish["rating"]):
        if is_safe(dish, state) and get_base_name(dish) not in in_cart | set(state.get("refused_dishes", [])):
            choices.setdefault(get_base_name(dish), dish)
    by_id = {dish["id"]: dish for dish in choices.values()}
    menu = [{"dish_id": dish["id"], "name": dish["name"], "spice": dish["spice_level"]} for dish in by_id.values()]

    def read_picks(message: AIMessage) -> list[str]:
        return [str(dish_id) for dish_id in message.tool_calls[0]["args"]["dish_ids"]]

    request = f"They want: {json.dumps(wish, ensure_ascii=False)}\nMenu: {json.dumps(menu, ensure_ascii=False)}"
    try:
        dish_ids = await ask_models(
            "pick",
            [SystemMessage(WISH_INSTRUCTIONS), HumanMessage(request)],
            [PICK_TOOL],
            read_picks,
            runtime.context.emit,
            must_use="pick_dishes",
        )
    except AllModelsFailedError:
        return []
    # The menu leaves out the restaurant, which the list of options shows. An invented id is ignored.
    place = {"restaurant_id": order.restaurant_id, "restaurant_name": order.restaurant_name, "eta_minutes": None}
    picked = [{**by_id[dish_id], **place} for dish_id in dict.fromkeys(dish_ids) if dish_id in by_id]
    return picked[:MAX_SUGGESTIONS]


async def look_elsewhere(wanted: str, order: Order, state: ChatState, runtime: Runtime[ChatContext]) -> None:
    """This restaurant doesn't sell it. Collect up to 3 dishes from places that do."""
    found = await search(state, runtime, wanted)
    dishes = list_dishes(found) if found["ok"] else []
    # Three different desserts are more useful than one dessert from three places.
    different = list({get_base_name(dish): dish for dish in reversed(dishes)}.values())[::-1]
    dishes = (different if len(different) > 1 else dishes)[:MAX_SUGGESTIONS]
    if not dishes and found.get("alternatives_kind") == "blocked":
        # It is sold, but not safe for this user. "I couldn't find it" would be wrong.
        allergies = set((await runtime.context.call_tool("get_profile"))["profile"]["allergens"])
        avoided = allergies | set(state.get("stated_allergens", []))
        order.problems.append(templates.build_blocked_note(wanted, found["filtered_note"], avoided, allergies))
        return
    order.problems.append(templates.build_not_sold_here_note(wanted, order.restaurant_name, bool(dishes)))
    order.from_elsewhere += [dish for dish in dishes if dish not in order.from_elsewhere]


async def start_next_order(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """The first order is placed, so carry on with the dishes from the other restaurant. It needs its own yes."""
    dishes = state["next_order_dishes"]
    portions = dishes[0].get("wanted")
    if portions is None:
        offer = show_options(state, [*state["notes"], "Now for your second order:"], dishes, runtime)
        return {**offer, "next_order_dishes": []}
    result = await runtime.context.call_tool(
        "add_to_cart",
        dish_id=dishes[0]["id"],
        quantity=portions,
        exclude_allergens=state.get("stated_allergens"),
        extra_diet=state.get("stated_diet"),
    )
    if not result["ok"]:
        return {**build_refusal(state["notes"], result["error"], runtime), "next_order_dishes": []}
    return {
        "notes": [*state["notes"], "Now for your second order."],
        "next_order_dishes": [],
        "suggested_dish_id": dishes[0]["id"],
        "next_step": "preview",
    }
