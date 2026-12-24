"""Whether a restaurant can take an order right now."""

from datetime import datetime

from app.config import get_settings
from app.models import Restaurant
from app.services.clock import to_local_time


def is_within_hours(restaurant: Restaurant, now: datetime) -> bool:
    """Compare the Indian clock time with the opening hours."""
    local_time = to_local_time(now).time()
    if restaurant.crosses_midnight:
        # 18:00-02:00 is open late in the evening OR early in the morning.
        return local_time >= restaurant.open_time or local_time < restaurant.close_time
    return restaurant.open_time <= local_time < restaurant.close_time


def is_open_now(restaurant: Restaurant, now: datetime) -> bool:
    """Open today and inside its hours."""
    return restaurant.is_open and is_within_hours(restaurant, now)


def find_closed_reason(restaurant: Restaurant, now: datetime) -> str | None:
    """Explain why the restaurant can't take an order, or return None if it can."""
    if not restaurant.is_open:
        return f"{restaurant.name} is closed today and is not taking orders."
    if get_settings().enforce_open_hours and not is_within_hours(restaurant, now):
        return f"{restaurant.name} is closed right now. It opens at {restaurant.open_time:%H:%M}."
    return None


def find_hours_warning(restaurant: Restaurant, now: datetime) -> str | None:
    """Warn when an order is allowed but falls outside the usual hours."""
    if is_within_hours(restaurant, now):
        return None
    hours = f"{restaurant.open_time:%H:%M} to {restaurant.close_time:%H:%M}"
    # Both facts come from the data: its open_hours and its is_open mark.
    return f"{restaurant.name} lists its hours as {hours}, but it is marked open, so it is still taking orders now."
