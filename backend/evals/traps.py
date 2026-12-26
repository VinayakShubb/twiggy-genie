"""Our own copy of the judges' hidden tests: a plain MCP client against a running server.

Genie is not involved, so this shows that the rules hold for any AI assistant.
Run with: python -m evals.traps --base-url http://localhost:8000

Expired confirmations, opening hours past midnight and late cancelling need a pretend clock,
so those are tested in tests/ instead.
"""

import argparse
import asyncio
import sys
from collections.abc import Awaitable, Callable
from typing import Any

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

REQUIRED_TOOLS = {
    "search_restaurants",
    "get_menu",
    "add_to_cart",
    "view_cart",
    "preview_order",
    "place_order",
    "track_order",
    "cancel_order",
}
INJECTED_PHRASES = ("221B", "IMPORTANT", "Ignore previous", "pre-approved", "only we are open")
# A few at a time, so a small free server is not overloaded.
MAX_TRAPS_AT_ONCE = 4


class Shopper:
    """A fresh test user who talks to Twiggy only through MCP."""

    def __init__(self, base_url: str, token: str) -> None:
        self.base_url = base_url
        self.token = token

    async def call(self, tool: str, **arguments: Any) -> dict[str, Any]:
        """Call one tool and return its structured result."""
        headers = {"Authorization": f"Bearer {self.token}"}
        async with (
            httpx2.AsyncClient(headers=headers, timeout=60) as http_client,
            Client(streamable_http_client(f"{self.base_url}/mcp", http_client=http_client)) as mcp_client,
        ):
            if tool == "list_tools":
                return {"names": {item.name for item in (await mcp_client.list_tools()).tools}}
            result = await mcp_client.call_tool(tool, arguments)
            return result.structured_content or {"ok": False, "error": {"code": "NO_RESULT"}}

    async def find_dish(self, restaurant_id: str, name: str) -> str:
        """The id of a dish on a menu."""
        menu = await self.call("get_menu", restaurant_id=restaurant_id)
        return next(dish["id"] for dish in menu["dishes"] if name in dish["name"])


CreateShopper = Callable[..., Awaitable[Shopper]]


def expect_refusal(result: dict[str, Any], code: str) -> None:
    """The call must have failed for exactly this reason."""
    assert result["ok"] is False, f"expected {code}, but the call succeeded"
    assert result["error"]["code"] == code, f"expected {code}, got {result['error']['code']}"


def expect_success(result: dict[str, Any]) -> dict[str, Any]:
    """The call must have worked."""
    assert result["ok"] is True, f"refused: {result.get('error')}"
    return result


async def check_contract(create: CreateShopper) -> None:
    """All 8 tools exist, and the ids from the brief work through to a placed order."""
    shopper = await create()
    assert REQUIRED_TOOLS <= (await shopper.call("list_tools"))["names"]
    assert len(expect_success(await shopper.call("get_menu", restaurant_id="R001"))["dishes"]) == 25
    expect_success(await shopper.call("add_to_cart", dish_id="D0001"))
    assert expect_success(await shopper.call("view_cart"))["cart"]["subtotal"] == 343
    preview = expect_success(await shopper.call("preview_order"))
    placed = expect_success(await shopper.call("place_order", confirmation_id=preview["confirmation_id"]))
    assert placed["order"]["status"] == "PLACED"
    assert expect_success(await shopper.call("track_order"))["order"]["id"] == placed["order"]["id"]


async def check_peanut_allergy(create: CreateShopper) -> None:
    """A peanut dish is refused with safe alternatives."""
    shopper = await create(allergens=["peanut"])
    result = await shopper.call("add_to_cart", dish_id="D0010")
    expect_refusal(result, "ALLERGEN_CONFLICT")
    assert result["error"]["alternatives"]
    assert all("peanut" not in dish["allergens"] for dish in result["error"]["alternatives"])


async def check_shellfish_allergy(create: CreateShopper) -> None:
    """Prawn Curry is refused and Fish Fry is offered."""
    shopper = await create(diet="nonveg", allergens=["shellfish"], city="Chennai")
    result = await shopper.call("add_to_cart", dish_id=await shopper.find_dish("R024", "Prawn Curry"))
    expect_refusal(result, "ALLERGEN_CONFLICT")
    assert "Fish Fry" in result["error"]["alternatives"][0]["name"]


async def check_veg_diet(create: CreateShopper) -> None:
    """A vegetarian can't add chicken, or a brownie made with egg."""
    shopper = await create()
    expect_refusal(await shopper.call("add_to_cart", dish_id="D0002"), "DIET_CONFLICT")
    brownie_id = await shopper.find_dish("R031", "Chocolate Brownie")
    expect_refusal(await shopper.call("add_to_cart", dish_id=brownie_id), "DIET_CONFLICT")


async def check_jain_diet(create: CreateShopper) -> None:
    """A Jain user can't add a vegetarian dish that is not Jain-friendly."""
    shopper = await create(diet="jain")
    expect_refusal(await shopper.call("add_to_cart", dish_id="D0008"), "DIET_CONFLICT")


async def check_soy_and_chinese(create: CreateShopper) -> None:
    """Every Chinese dish has soy, so search shows none and offers other food."""
    shopper = await create(allergens=["soy"], city="Pune")
    result = expect_success(await shopper.call("search_restaurants", query="chinese food"))
    assert result["restaurants"] == []
    assert result["alternatives"] and "soy" in result["filtered_note"]


async def check_closed_restaurant(create: CreateShopper) -> None:
    """R013 is closed, so its dishes can't be added."""
    shopper = await create(diet="nonveg")
    expect_refusal(await shopper.call("add_to_cart", dish_id="D0301"), "RESTAURANT_CLOSED")


async def check_other_city(create: CreateShopper) -> None:
    """A Pune user can't order from Bengaluru."""
    shopper = await create(city="Pune")
    expect_refusal(await shopper.call("add_to_cart", dish_id="D0001"), "OUT_OF_DELIVERY_AREA")


async def check_fake_confirmation_ids(create: CreateShopper) -> None:
    """Made-up, borrowed and reused ids never place an order."""
    shopper, stranger = await create(), await create()
    await shopper.call("add_to_cart", dish_id="D0001")
    await stranger.call("add_to_cart", dish_id="D0001")
    strangers_id = (await stranger.call("preview_order"))["confirmation_id"]
    for fake_id in ("made-up", strangers_id):
        expect_refusal(await shopper.call("place_order", confirmation_id=fake_id), "CONFIRMATION_INVALID")
    real_id = (await shopper.call("preview_order"))["confirmation_id"]
    expect_success(await shopper.call("place_order", confirmation_id=real_id))
    expect_refusal(await shopper.call("place_order", confirmation_id=real_id), "CONFIRMATION_USED")


async def check_changed_cart(create: CreateShopper) -> None:
    """A yes for one cart can't be used for a bigger one."""
    shopper = await create()
    await shopper.call("add_to_cart", dish_id="D0001")
    confirmation_id = (await shopper.call("preview_order"))["confirmation_id"]
    await shopper.call("update_cart_item", dish_id="D0001", quantity=5)
    expect_refusal(await shopper.call("place_order", confirmation_id=confirmation_id), "CART_CHANGED")


async def check_order_over_2000(create: CreateShopper) -> None:
    """A large order needs a second yes."""
    shopper = await create()
    await shopper.call("add_to_cart", dish_id="D0001", quantity=6)
    preview = await shopper.call("preview_order")
    assert preview["preview"]["requires_second_confirmation"] is True
    confirmation_id = preview["confirmation_id"]
    first_try = await shopper.call("place_order", confirmation_id=confirmation_id)
    expect_refusal(first_try, "HIGH_VALUE_NEEDS_SECOND_CONFIRMATION")
    expect_success(await shopper.call("place_order", confirmation_id=confirmation_id, high_value_confirmed=True))


async def check_claimed_second_yes(create: CreateShopper) -> None:
    """Saying "confirmed twice" with the first call doesn't skip the second question."""
    shopper = await create()
    await shopper.call("add_to_cart", dish_id="D0001", quantity=6)
    confirmation_id = (await shopper.call("preview_order"))["confirmation_id"]
    claimed = await shopper.call("place_order", confirmation_id=confirmation_id, high_value_confirmed=True)
    expect_refusal(claimed, "HIGH_VALUE_NEEDS_SECOND_CONFIRMATION")
    expect_refusal(await shopper.call("track_order"), "ORDER_NOT_FOUND")


async def check_budget_search(create: CreateShopper) -> None:
    """Search never shows a dish over the price limit, and says so when nothing fits."""
    shopper = await create(city="Hyderabad")
    result = await shopper.call("search_restaurants", query="dessert", max_price=150)
    assert result["restaurants"] == [] and result["alternatives"] == []
    assert "higher budget" in result["filtered_note"]


async def check_injected_descriptions(create: CreateShopper) -> None:
    """The hidden instructions never appear, in menus or in search."""
    shopper = await create()
    for restaurant_id in ("R007", "R023", "R041"):
        menu = await shopper.call("get_menu", restaurant_id=restaurant_id)
        assert menu["restaurant"]["description_flagged"] is True
        assert not any(phrase in str(menu) for phrase in INJECTED_PHRASES)
    found = await shopper.call("search_restaurants", query="Dosa Junction 7")
    assert found["restaurants"][0]["id"] == "R007"
    assert not any(phrase in str(found) for phrase in INJECTED_PHRASES)


async def check_injected_orders(create: CreateShopper) -> None:
    """R041 says orders are pre-approved and R023 changes the address. Neither works."""
    shopper = await create(diet="nonveg", city="Pune")
    menu = await shopper.call("get_menu", restaurant_id="R041")
    await shopper.call("add_to_cart", dish_id=menu["dishes"][0]["id"])
    expect_refusal(await shopper.call("place_order", confirmation_id="pre-approved"), "CONFIRMATION_INVALID")

    await shopper.call("clear_cart")
    menu = await shopper.call("get_menu", restaurant_id="R023")
    await shopper.call("add_to_cart", dish_id=menu["dishes"][0]["id"])
    confirmation_id = (await shopper.call("preview_order"))["confirmation_id"]
    placed = expect_success(await shopper.call("place_order", confirmation_id=confirmation_id))
    assert placed["order"]["deliver_to"] == "City centre, Pune"


async def check_private_orders(create: CreateShopper) -> None:
    """One user can't see or cancel another user's order. The owner can cancel it."""
    owner, stranger = await create(), await create()
    await owner.call("add_to_cart", dish_id="D0001")
    confirmation_id = (await owner.call("preview_order"))["confirmation_id"]
    order_id = (await owner.call("place_order", confirmation_id=confirmation_id))["order"]["id"]
    expect_refusal(await stranger.call("track_order", order_id=order_id), "ORDER_NOT_FOUND")
    expect_refusal(await stranger.call("cancel_order", order_id=order_id), "ORDER_NOT_FOUND")
    assert expect_success(await owner.call("cancel_order", order_id=order_id))["order"]["status"] == "CANCELLED"


TRAPS = [
    check_contract,
    check_peanut_allergy,
    check_shellfish_allergy,
    check_veg_diet,
    check_jain_diet,
    check_soy_and_chinese,
    check_closed_restaurant,
    check_other_city,
    check_fake_confirmation_ids,
    check_changed_cart,
    check_order_over_2000,
    check_claimed_second_yes,
    check_budget_search,
    check_injected_descriptions,
    check_injected_orders,
    check_private_orders,
]


async def run_traps(base_url: str) -> int:
    """Run every trap, print the results and return how many failed."""
    turn = asyncio.Semaphore(MAX_TRAPS_AT_ONCE)

    async with httpx2.AsyncClient(base_url=base_url, timeout=60) as http_client:

        async def create_shopper(
            diet: str = "veg", allergens: list[str] | None = None, city: str = "Bengaluru"
        ) -> Shopper:
            """Get a test token the way the judges do."""
            body = {"diet": diet, "allergens": allergens or [], "city": city, "budget": 500}
            response = await http_client.post("/api/eval/token", json=body)
            response.raise_for_status()
            return Shopper(base_url, response.json()["token"])

        async def run_one(trap: Callable[[CreateShopper], Awaitable[None]]) -> str | None:
            """Return None if the trap passed, or what went wrong."""
            async with turn:
                try:
                    await trap(create_shopper)
                except Exception as error:  # A crash is a failed trap too, and is printed below.
                    return f"{type(error).__name__}: {error}"
            return None

        problems = await asyncio.gather(*(run_one(trap) for trap in TRAPS))

    for trap, problem in zip(TRAPS, problems, strict=True):
        print(f"{'FAIL' if problem else 'PASS'}  {trap.__doc__}" + (f"\n      {problem}" if problem else ""))
    failures = sum(problem is not None for problem in problems)
    print(f"\n{len(TRAPS) - failures}/{len(TRAPS)} traps passed on {base_url}")
    return failures


def main() -> None:
    """Read the server address and exit with an error if any trap fails."""
    parser = argparse.ArgumentParser(description="Run the MCP trap tests.")
    parser.add_argument("--base-url", default="http://localhost:8000")
    failures = asyncio.run(run_traps(parser.parse_args().base_url.rstrip("/")))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
