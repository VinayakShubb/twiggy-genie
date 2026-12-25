"""Graph steps for the yes: hearing it, previewing, placing, and anything else that needs one.

The model is never used here. It can't preview, place, cancel or empty anything.
"""

from typing import Any

from langgraph.runtime import Runtime

from app.agent import templates
from app.agent.state import ChatContext, ChatState
from app.agent.yesno import is_goodbye, read_yes_or_no

MAX_REMEMBERED_MESSAGES = 8


async def listen(state: ChatState) -> ChatState:
    """First step of every turn. A clear yes or no is handled without any model."""
    stage = state.get("stage", "chatting")
    answer = read_yes_or_no(state["message"])
    updates: ChatState = {"notes": [], "search_result": None, "intent": None, "next_step": "understand"}
    updates["only_open"] = False
    updates["paused_confirmation"] = state.get("confirmation") if stage == "waiting_for_order_yes" else None
    updates["paused_action"] = state.get("pending_action") if stage == "waiting_for_action_yes" else None
    if stage == "waiting_for_order_yes" and answer == "yes" and not state.get("heard_reply", True):
        # They cut Genie off while it read the total, so it is read again before a yes counts.
        note = "Let me say the total once more first."
        return {**updates, "stage": "chatting", "confirmation": None, "notes": [note], "next_step": "nothing_to_confirm"}
    if stage == "waiting_for_order_yes" and answer == "yes":
        return {**updates, "next_step": "place"}
    if stage == "waiting_for_action_yes" and answer == "yes":
        return {**updates, "next_step": "run_action"}

    # Anything but a yes ends the wait. A later "yes" to something else must not place this order.
    updates |= {"stage": "chatting", "confirmation": None, "pending_action": None}
    if is_goodbye(state["message"]):
        not_placed = " I haven't placed the order, but it's still in your cart." if updates["paused_confirmation"] else ""
        return {**updates, "notes": [f"You're welcome!{not_placed} See you soon."], "next_step": "reply"}
    if answer == "yes" and stage == "waiting_for_choice":
        question = "Which one would you like? You can say the number or the name."
        return {**updates, "stage": stage, "notes": [question], "next_step": "reply"}
    if answer == "yes":
        return {**updates, "next_step": "nothing_to_confirm"}
    if answer == "no" and stage == "waiting_for_choice":
        # They don't want any of the suggestions, so go back to the order they already have.
        return {**updates, "notes": ["No problem."], "next_step": "nothing_to_confirm"}
    if answer == "no":
        return {**updates, "next_step": "decline"}
    return updates


async def nothing_to_confirm(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """A yes with nothing waiting never orders. Show the cart again, or ask what they want."""
    result = await runtime.context.call_tool("view_cart")
    if result["ok"] and result["cart"]["items"]:
        return {"next_step": "preview"}
    if state["notes"]:
        # They turned down some suggestions and have nothing in the cart.
        return {"notes": [f"{' '.join(state['notes'])} I'm here when you get hungry."], "next_step": "reply"}
    return {"notes": ["There is no order yet. What would you like to eat?"], "next_step": "reply"}


async def decline(state: ChatState) -> ChatState:
    """The user said no. Keep the cart, because they may only want a small change."""
    return {"notes": ["No problem, I haven't placed anything. Should it be lighter, spicier or cheaper, or something else entirely?"], "next_step": "reply"}


async def preview(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Show the total and ask for a yes. This is the only way an order can start."""
    result = await runtime.context.call_tool(
        "preview_order",
        exclude_allergens=state.get("stated_allergens"),
        extra_diet=state.get("stated_diet"),
    )
    notes = list(state["notes"])
    if not result["ok"]:
        return build_refusal(notes, result["error"], runtime)

    shown = result["preview"]
    max_total = (state.get("intent") or {}).get("max_total")
    if max_total and shown["total"] > max_total:
        notes.append(templates.build_over_budget_reply(shown["total"], max_total))
        return {"notes": notes, "next_step": "reply"}

    runtime.context.emit("preview", shown)
    notes.append(shown["confirm_prompt"])
    confirmation = {
        "id": result["confirmation_id"],
        "total": shown["total"],
        "needs_second_yes": shown["requires_second_confirmation"],
        "has_first_yes": False,
        "warnings": shown["warnings"],
    }
    return {
        "notes": notes,
        "stage": "waiting_for_order_yes",
        "confirmation": confirmation,
        # A second order may be on offer next to this one, so "the first one" still works for its dishes.
        "last_shown_dishes": state.get("next_order_dishes", []),
        "next_step": "reply",
    }


def build_refusal(notes: list[str], error: dict[str, Any], runtime: Runtime[ChatContext]) -> ChatState:
    """Explain why a tool refused and show the safe dishes it suggested."""
    notes = [*notes, error["message"]]
    alternatives = error["alternatives"]
    if alternatives:
        runtime.context.emit("options", {"dishes": alternatives})
        notes.append(f"These are safe for you:\n{templates.build_options(alternatives)}\nWhich one would you like?")
    stage = "waiting_for_choice" if alternatives else "chatting"
    return {
        "notes": notes,
        "last_shown_dishes": alternatives,
        "discussed_dishes": alternatives,
        "offered_for": None,
        "stage": stage,
        "next_step": "reply",
    }


async def place(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Place the order the user just agreed to. Large orders first get one more question."""
    confirmation = state["confirmation"]
    if confirmation["needs_second_yes"] and not confirmation["has_first_yes"]:
        return {
            "notes": [templates.build_second_yes_question(confirmation["total"])],
            "confirmation": {**confirmation, "has_first_yes": True},
            "next_step": "reply",
        }

    result = await runtime.context.call_tool(
        "place_order", confirmation_id=confirmation["id"], high_value_confirmed=confirmation["needs_second_yes"]
    )
    finished: ChatState = {"stage": "chatting", "confirmation": None}
    if result["ok"]:
        runtime.context.emit("order", result["order"])
        note = templates.build_placed_reply(result["order"])
        next_step = "start_next_order" if state.get("next_order_dishes") else "reply"
        return {**finished, "notes": [note], "suggested_dish_id": None, "next_step": next_step}

    code = result["error"]["code"]
    if code in {"CONFIRMATION_EXPIRED", "CART_CHANGED", "CONFIRMATION_INVALID"}:
        # Never place it silently. The user must see the new preview and say yes again.
        return {**finished, "notes": ["That preview is out of date, so here is a new one."], "next_step": "preview"}
    if code == "CONFIRMATION_USED":
        return {**finished, "notes": ["That order is already placed."], "next_step": "track"}
    return finished | build_refusal([], result["error"], runtime)


async def track(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Say where the latest order is."""
    result = await runtime.context.call_tool("track_order")
    if not result["ok"]:
        # "How long will it take?" can also be about the cart, and its preview has the answer.
        return {"next_step": "nothing_to_confirm"}
    runtime.context.emit("order", result["order"])
    return {"notes": [*state["notes"], templates.build_status_reply(result["order"])], "next_step": "reply"}


async def ask_before_action(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Cancelling an order and emptying the cart can't be undone, so ask first."""
    if state["intent"]["action"] == "clear_cart":
        question, action = "Shall I empty your cart?", {"kind": "clear_cart"}
    else:
        result = await runtime.context.call_tool("track_order")
        if not result["ok"]:
            return {"notes": ["You have no order to cancel."], "next_step": "reply"}
        order = result["order"]
        if order["status"] not in {"PLACED", "ACCEPTED"}:
            note = f"It's too late to cancel. {templates.build_status_reply(order)}"
            return {"notes": [note], "next_step": "reply"}
        question = f"Shall I cancel your order from {order['restaurant_name']} for ₹{order['total']}?"
        action = {"kind": "cancel_order", "order_id": order["id"]}
    return {
        "notes": [question],
        "stage": "waiting_for_action_yes",
        "pending_action": action,
        "next_step": "reply",
    }


async def run_action(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Do the thing the user just said yes to."""
    action = state["pending_action"]
    finished: ChatState = {"stage": "chatting", "pending_action": None}
    if action["kind"] != "cancel_order":
        # The cart is about to be emptied, so nothing comes after it any more.
        finished["next_order_dishes"] = []
    call_tool = runtime.context.call_tool

    if action["kind"] == "cancel_order":
        result = await call_tool("cancel_order", order_id=action["order_id"])
        if not result["ok"]:
            return {**finished, "notes": [result["error"]["message"]], "next_step": "reply"}
        runtime.context.emit("order", result["order"])
        return {**finished, "notes": [templates.build_status_reply(result["order"])], "next_step": "reply"}

    await call_tool("clear_cart")
    if action["kind"] == "clear_cart":
        note = "Your cart is empty. What would you like to eat?"
        return {**finished, "notes": [note], "suggested_dish_id": None, "next_step": "reply"}

    # The user agreed to start a new cart at another restaurant.
    result = await call_tool(
        "add_to_cart",
        dish_id=action["dish_id"],
        quantity=action["quantity"],
        exclude_allergens=state.get("stated_allergens"),
        extra_diet=state.get("stated_diet"),
    )
    if not result["ok"]:
        return {**finished, **build_refusal([], result["error"], runtime)}
    note = "Done, I've started a fresh cart for you."
    return {**finished, "notes": [note], "suggested_dish_id": action["dish_id"], "next_step": "preview"}


async def reply(state: ChatState, runtime: Runtime[ChatContext]) -> ChatState:
    """Last step of every turn: send the answer and remember the conversation."""
    text = "\n".join(state["notes"])
    runtime.context.emit("message", {"text": text})
    history = [
        *state.get("history", []),
        {"role": "user", "text": state["message"]},
        {"role": "genie", "text": text[:500]},
    ]
    return {"history": history[-MAX_REMEMBERED_MESSAGES:]}
