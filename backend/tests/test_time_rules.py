"""Checks opening hours, travel time and the order simulator with a pretend clock. No database needed."""

from datetime import UTC, datetime, time, timedelta

import pytest

from app.config import get_settings
from app.models import Order, Restaurant
from app.services.locations import CITY_CENTRES, Location, get_distance_km, get_travel_minutes
from app.services.opening_hours import find_closed_reason, find_hours_warning, is_open_now
from app.services.simulator import get_current_status, get_remaining_minutes, get_timeline, schedule_order, stop_order

PLACED_AT = datetime(2026, 12, 22, 7, 0, tzinfo=UTC)


def at_india_time(clock_time: str) -> datetime:
    """A moment on 22 December at this Indian time."""
    return datetime.fromisoformat(f"2026-12-22T{clock_time}:00+05:30")


def make_restaurant(opens: str, closes: str, is_open: bool = True) -> Restaurant:
    """A restaurant with these hours."""
    opening, closing = time.fromisoformat(opens), time.fromisoformat(closes)
    return Restaurant(
        name="Test Kitchen", open_time=opening, close_time=closing, crosses_midnight=closing < opening, is_open=is_open
    )


def make_order(prep_minutes: int = 10, eta_minutes: int = 26) -> Order:
    """A freshly placed order."""
    order = Order(placed_at=PLACED_AT, eta_minutes=eta_minutes)
    schedule_order(order, prep_minutes)
    return order


@pytest.mark.parametrize(
    ("clock_time", "day_place_open", "late_place_open"),
    [
        ("09:59", False, False),
        ("10:00", True, False),
        ("18:00", True, True),
        ("22:59", True, True),
        ("23:00", False, True),
        ("01:59", False, True),
        ("02:00", False, False),
    ],
)
def test_open_now_including_past_midnight(clock_time: str, day_place_open: bool, late_place_open: bool) -> None:
    now = at_india_time(clock_time)
    assert is_open_now(make_restaurant("10:00", "23:00"), now) == day_place_open
    assert is_open_now(make_restaurant("18:00", "02:00"), now) == late_place_open


def test_closed_today_is_always_refused() -> None:
    restaurant = make_restaurant("10:00", "23:00", is_open=False)
    assert "closed today" in (find_closed_reason(restaurant, at_india_time("12:00")) or "")


def test_outside_hours_only_warns_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(get_settings(), "enforce_open_hours", False)
    restaurant = make_restaurant("10:00", "23:00")
    assert find_closed_reason(restaurant, at_india_time("03:00")) is None
    assert "10:00 to 23:00" in (find_hours_warning(restaurant, at_india_time("03:00")) or "")
    assert find_hours_warning(restaurant, at_india_time("12:00")) is None


def test_outside_hours_is_refused_when_the_setting_is_on(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(get_settings(), "enforce_open_hours", True)
    reason = find_closed_reason(make_restaurant("10:00", "23:00"), at_india_time("03:00"))
    assert reason == "Test Kitchen is closed right now. It opens at 10:00."


def test_travel_time() -> None:
    assert get_travel_minutes(0) == 0
    assert get_travel_minutes(10) == 24  # 10 km at 25 km/h
    assert get_travel_minutes(10.1) == 25  # rounded up
    chaat_hub = Location(13.04221, 77.61355)
    assert get_distance_km(chaat_hub, CITY_CENTRES["Bengaluru"]) == pytest.approx(8.73, abs=0.05)


@pytest.mark.parametrize(
    ("minutes", "status"),
    [
        (0, "PLACED"),
        (0.5, "ACCEPTED"),
        (2, "PREPARING"),
        (12, "OUT_FOR_DELIVERY"),
        (25.9, "OUT_FOR_DELIVERY"),
        (26, "DELIVERED"),
        (5000, "DELIVERED"),
    ],
)
def test_order_moves_through_every_status(monkeypatch: pytest.MonkeyPatch, minutes: float, status: str) -> None:
    monkeypatch.setattr(get_settings(), "sim_speed", 1.0)
    assert get_current_status(make_order(), PLACED_AT + timedelta(minutes=minutes)) == status


def test_statuses_stay_in_order_for_a_restaurant_next_door() -> None:
    times = [time for _, time in get_timeline(make_order(prep_minutes=10, eta_minutes=11), PLACED_AT + timedelta(days=1))]
    assert len(times) == 5
    assert times == sorted(times)


def test_cancelled_order_stays_cancelled() -> None:
    order = make_order()
    stop_order(order, PLACED_AT + timedelta(seconds=10))
    much_later = PLACED_AT + timedelta(hours=5)
    assert [status for status, _ in get_timeline(order, much_later)] == ["PLACED", "CANCELLED"]
    assert get_remaining_minutes(order, much_later) == 0
