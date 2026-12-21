"""Pretends to be the restaurant and the rider, by working out an order's status from the time.

The time of every step is saved when the order is placed. The status is then just "the last
step whose time has passed". Nothing runs in the background, so a server that slept or
restarted still gives the right answer.
"""

import math
from datetime import datetime, timedelta

from app.config import get_settings
from app.models import Order

ACCEPT_AFTER_MINUTES = 0.5
PREPARE_AFTER_MINUTES = 2

CANCELLABLE_STATUSES = {"PLACED", "ACCEPTED"}


def schedule_order(order: Order, prep_minutes: int) -> None:
    """Save when the order will reach each status."""

    def get_time_after(minutes: float) -> datetime:
        """A moment after the order was placed. SIM_SPEED makes demos faster."""
        return order.placed_at + timedelta(minutes=minutes * get_settings().sim_speed)

    # The rider must leave at least a minute before arriving, even for a restaurant next door.
    leave_after_minutes = min(PREPARE_AFTER_MINUTES + prep_minutes, order.eta_minutes - 1)
    order.accepted_at = get_time_after(ACCEPT_AFTER_MINUTES)
    order.preparing_at = get_time_after(PREPARE_AFTER_MINUTES)
    order.out_for_delivery_at = get_time_after(leave_after_minutes)
    order.delivered_at = get_time_after(order.eta_minutes)


def get_timeline(order: Order, now: datetime) -> list[tuple[str, datetime]]:
    """Every status the order has reached so far, oldest first."""
    steps = [
        ("PLACED", order.placed_at),
        ("ACCEPTED", order.accepted_at),
        ("PREPARING", order.preparing_at),
        ("OUT_FOR_DELIVERY", order.out_for_delivery_at),
        ("DELIVERED", order.delivered_at),
        ("CANCELLED", order.cancelled_at),
    ]
    return [(status, time) for status, time in steps if time is not None and time <= now]


def get_current_status(order: Order, now: datetime) -> str:
    """The last status the order has reached."""
    return get_timeline(order, now)[-1][0]


def get_remaining_minutes(order: Order, now: datetime) -> int:
    """Minutes until delivery, or 0 once it is delivered or cancelled."""
    if order.delivered_at is None or order.delivered_at <= now:
        return 0
    return math.ceil((order.delivered_at - now).total_seconds() / 60)


def stop_order(order: Order, now: datetime) -> None:
    """Cancel the order and remove the steps that will no longer happen."""
    if order.accepted_at is not None and order.accepted_at > now:
        order.accepted_at = None
    order.preparing_at = None
    order.out_for_delivery_at = None
    order.delivered_at = None
    order.cancelled_at = now
