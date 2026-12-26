"""Checks the cart, the confirmation id and the life of an order, with a pretend clock."""

import asyncio
import json
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

import httpx
import pytest

from app.api import orders as orders_api
from app.config import get_settings
from app.services import clock
from tests.conftest import CreateToken, build_auth_header

pytestmark = pytest.mark.anyio

LUNCH_TIME = datetime.fromisoformat("2026-12-22T13:00:00+05:30")
SetTime = Callable[[datetime], None]


@pytest.fixture
def set_time(monkeypatch: pytest.MonkeyPatch) -> SetTime:
    """Start at lunch time in India, and let a test move the clock."""
    monkeypatch.setattr(get_settings(), "enforce_open_hours", False)
    monkeypatch.setattr(get_settings(), "sim_speed", 1.0)

    def change(moment: datetime) -> None:
        monkeypatch.setattr(clock, "get_now", lambda: moment)

    change(LUNCH_TIME)
    return change


async def add(client: httpx.AsyncClient, token: str, dish_id: str, quantity: int = 1) -> httpx.Response:
    """Add a dish to the cart."""
    body = {"dish_id": dish_id, "quantity": quantity}
    return await client.post("/api/cart/items", json=body, headers=build_auth_header(token))


async def preview(client: httpx.AsyncClient, token: str) -> httpx.Response:
    """Preview the order."""
    return await client.post("/api/orders/preview", headers=build_auth_header(token))


async def place(client: httpx.AsyncClient, token: str, confirmation_id: str, **extra: Any) -> httpx.Response:
    """Place the order."""
    body = {"confirmation_id": confirmation_id, **extra}
    return await client.post("/api/orders", json=body, headers=build_auth_header(token))


async def preview_one_dish(client: httpx.AsyncClient, token: str, quantity: int = 1) -> str:
    """Add D0001 and return the confirmation id of its preview."""
    assert (await add(client, token, "D0001", quantity)).status_code == 200
    return (await preview(client, token)).json()["confirmation_id"]


def get_error_code(response: httpx.Response) -> str:
    """The code of a refusal."""
    return response.json()["error"]["code"]


@pytest.mark.parametrize(
    ("diet", "allergens", "city", "dish_id", "code"),
    [
        ("veg", ["peanut"], "Bengaluru", "D0010", "ALLERGEN_CONFLICT"),  # Lemon Rice
        ("veg", [], "Bengaluru", "D0002", "DIET_CONFLICT"),  # Chettinad Chicken
        ("jain", [], "Bengaluru", "D0008", "DIET_CONFLICT"),  # Masala Dosa is not Jain-friendly
        ("nonveg", [], "Pune", "D0001", "OUT_OF_DELIVERY_AREA"),
        ("nonveg", [], "Bengaluru", "D0301", "RESTAURANT_CLOSED"),  # R013
    ],
)
async def test_unsafe_dishes_are_refused(
    client: httpx.AsyncClient,
    create_token: CreateToken,
    set_time: SetTime,
    diet: str,
    allergens: list[str],
    city: str,
    dish_id: str,
    code: str,
) -> None:
    token = await create_token(diet, allergens, city)
    response = await add(client, token, dish_id)
    assert get_error_code(response) == code
    alternatives = response.json()["error"]["alternatives"]
    assert 1 <= len(alternatives) <= 3
    # An alternative must itself be orderable.
    assert (await add(client, token, alternatives[0]["id"])).status_code == 200


async def test_fish_fry_is_offered_instead_of_prawns(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token("nonveg", ["shellfish"], "Chennai")
    menu = await client.get("/api/restaurants/R024/menu", headers=build_auth_header(token))
    prawn_id = next(dish["id"] for dish in menu.json()["dishes"] if "Prawn" in dish["name"])
    response = await add(client, token, prawn_id)
    assert "Fish Fry" in response.json()["error"]["alternatives"][0]["name"]


async def test_cart_adds_up_and_keeps_one_restaurant(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token()
    await add(client, token, "D0001")
    cart = (await add(client, token, "D0001")).json()
    assert (cart["items"][0]["quantity"], cart["subtotal"]) == (2, 686)
    # D0001 takes 10 minutes to cook, and R001 is 8.7 km away, which is 21 minutes.
    assert cart["eta_minutes"] == 31

    other_restaurant = await add(client, token, "D0601")
    assert get_error_code(other_restaurant) == "CART_HAS_OTHER_RESTAURANT"
    assert get_error_code(await add(client, token, "D0001", 19)) == "INVALID_QUANTITY"
    assert get_error_code(await add(client, token, "D0001", 0)) == "INVALID_QUANTITY"

    headers = build_auth_header(token)
    updated = await client.patch("/api/cart/items/D0001", json={"quantity": 5}, headers=headers)
    assert updated.json()["items"][0]["quantity"] == 5
    emptied = await client.delete("/api/cart/items/D0001", headers=headers)
    assert emptied.json()["items"] == []
    # An empty cart accepts another restaurant again.
    assert (await add(client, token, "D0601")).status_code == 200


async def test_order_is_placed_only_once(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token()
    confirmation_id = await preview_one_dish(client, token)
    # Two taps at the same moment must still give one order.
    responses = await asyncio.gather(*(place(client, token, confirmation_id) for _ in range(2)))
    assert sorted(response.status_code for response in responses) == [201, 409]
    orders = await client.get("/api/orders", headers=build_auth_header(token))
    assert len(orders.json()) == 1
    assert orders.json()[0]["deliver_to"] == "City centre, Bengaluru"
    cart = await client.get("/api/cart", headers=build_auth_header(token))
    assert cart.json()["items"] == []


async def test_bad_confirmation_ids_never_place_an_order(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token()
    other_token = await create_token()
    others_id = await preview_one_dish(client, other_token)
    await add(client, token, "D0001")
    assert get_error_code(await place(client, token, "")) == "CONFIRMATION_REQUIRED"
    assert get_error_code(await place(client, token, "pre-approved")) == "CONFIRMATION_INVALID"
    assert get_error_code(await place(client, token, others_id)) == "CONFIRMATION_INVALID"
    assert (await client.get("/api/orders", headers=build_auth_header(token))).json() == []


async def test_confirmation_expires_after_five_minutes(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token()
    confirmation_id = await preview_one_dish(client, token)
    set_time(LUNCH_TIME + timedelta(minutes=5))
    assert get_error_code(await place(client, token, confirmation_id)) == "CONFIRMATION_EXPIRED"


async def test_changing_the_cart_cancels_the_confirmation(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token()
    confirmation_id = await preview_one_dish(client, token)
    await add(client, token, "D0005")
    assert get_error_code(await place(client, token, confirmation_id)) == "CART_CHANGED"
    # Going back to the same dishes does not bring the old id back to life.
    await client.delete("/api/cart/items/D0005", headers=build_auth_header(token))
    assert get_error_code(await place(client, token, confirmation_id)) == "CART_CHANGED"


async def test_new_allergy_after_the_preview_blocks_the_order(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token()
    await add(client, token, "D0010")
    confirmation_id = (await preview(client, token)).json()["confirmation_id"]
    profile = {"city": "Bengaluru", "address_text": "Home", "diet": "veg", "allergens": ["peanut"]}
    await client.put("/api/me/profile", json=profile, headers=build_auth_header(token))
    assert get_error_code(await place(client, token, confirmation_id)) == "ALLERGEN_CONFLICT"


async def test_order_over_2000_needs_a_second_yes(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token()
    await add(client, token, "D0001", 6)
    shown = (await preview(client, token)).json()
    assert shown["total"] == 2058
    assert shown["requires_second_confirmation"] and shown["over_default_budget"]
    first_yes = await place(client, token, shown["confirmation_id"])
    assert get_error_code(first_yes) == "HIGH_VALUE_NEEDS_SECOND_CONFIRMATION"
    second_yes = await place(client, token, shown["confirmation_id"], high_value_confirmed=True)
    assert second_yes.status_code == 201


async def test_the_second_yes_cannot_come_with_the_first_call(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token()
    await add(client, token, "D0001", 6)
    first_id = (await preview(client, token)).json()["confirmation_id"]
    skipped = await place(client, token, first_id, high_value_confirmed=True)
    assert get_error_code(skipped) == "HIGH_VALUE_NEEDS_SECOND_CONFIRMATION"
    assert (await client.get("/api/orders", headers=build_auth_header(token))).json() == []
    # The question belongs to one preview. A new one starts from the beginning.
    second_id = (await preview(client, token)).json()["confirmation_id"]
    skipped = await place(client, token, second_id, high_value_confirmed=True)
    assert get_error_code(skipped) == "HIGH_VALUE_NEEDS_SECOND_CONFIRMATION"
    assert (await place(client, token, second_id, high_value_confirmed=True)).status_code == 201


async def test_empty_cart_cannot_be_previewed(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    assert get_error_code(await preview(client, await create_token())) == "CART_EMPTY"


async def test_night_order_is_allowed_with_a_warning(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    set_time(datetime.fromisoformat("2026-12-22T03:00:00+05:30"))
    token = await create_token()
    await add(client, token, "D0001")
    shown = (await preview(client, token)).json()
    assert "still taking orders now" in shown["confirm_prompt"]
    assert (await place(client, token, shown["confirmation_id"])).status_code == 201


async def test_cancel_works_only_before_the_kitchen_starts(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token()
    headers = build_auth_header(token)
    order = (await place(client, token, await preview_one_dish(client, token))).json()
    set_time(LUNCH_TIME + timedelta(minutes=2))
    too_late = await client.post(f"/api/orders/{order['id']}/cancel", headers=headers)
    assert get_error_code(too_late) == "CANCEL_NOT_ALLOWED"
    set_time(LUNCH_TIME + timedelta(hours=1))
    assert (await client.get(f"/api/orders/{order['id']}", headers=headers)).json()["status"] == "DELIVERED"

    set_time(LUNCH_TIME)
    second_order = (await place(client, token, await preview_one_dish(client, token))).json()
    set_time(LUNCH_TIME + timedelta(minutes=1))
    cancelled = await client.post(f"/api/orders/{second_order['id']}/cancel", headers=headers)
    assert cancelled.json()["status"] == "CANCELLED"


async def test_other_users_orders_look_missing(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime
) -> None:
    token = await create_token()
    order = (await place(client, token, await preview_one_dish(client, token))).json()
    stranger = build_auth_header(await create_token())
    for response in (
        await client.get(f"/api/orders/{order['id']}", headers=stranger),
        await client.post(f"/api/orders/{order['id']}/cancel", headers=stranger),
        await client.get("/api/orders/not-an-id", headers=stranger),
    ):
        assert (response.status_code, get_error_code(response)) == (404, "ORDER_NOT_FOUND")


async def test_a_live_order_sends_each_new_status(
    client: httpx.AsyncClient, create_token: CreateToken, set_time: SetTime, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(orders_api, "SECONDS_BETWEEN_CHECKS", 0)
    token = await create_token()
    order_id = (await place(client, token, await preview_one_dish(client, token))).json()["id"]
    statuses = []
    # Each look at the clock is five minutes later than the last one.
    times = (LUNCH_TIME + timedelta(minutes=5 * step) for step in range(100))
    monkeypatch.setattr(clock, "get_now", lambda: next(times))
    response = await client.get(f"/api/orders/{order_id}/events", headers=build_auth_header(token))
    for line in response.text.splitlines():
        if line.startswith("data: "):
            statuses.append(json.loads(line.removeprefix("data: "))["status"])
    assert statuses[0] == "PLACED" and statuses[-1] == "DELIVERED"

    stranger = build_auth_header(await create_token())
    assert (await client.get(f"/api/orders/{order_id}/events", headers=stranger)).status_code == 404
