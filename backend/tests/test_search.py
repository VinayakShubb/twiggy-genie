"""Checks search: understanding the words, filters, and the dataset traps."""

from typing import Any

import httpx
import pytest

from app.services.search_text import get_words, split_query, understand_words
from tests.conftest import CreateToken, build_auth_header


def test_limits_are_read_from_the_text() -> None:
    query = split_query("Something spicy under ₹300 in 30 minutes, no peanuts, dairy-free")
    assert (query.max_price, query.max_eta_minutes) == (300, 30)
    assert query.unwanted_allergens == {"peanut", "dairy"}
    meaning = understand_words(query.words)
    assert meaning.words == set()
    assert meaning.spice_min == 3


def test_plurals_and_non_veg() -> None:
    assert get_words("Paneer Biryanis") == {"paneer", "biryani"}
    assert understand_words(split_query("non-veg biryani").words).veg_only is False
    assert understand_words(split_query("veg biryani").words).veg_only is True


async def search(client: httpx.AsyncClient, token: str, **filters: Any) -> dict[str, Any]:
    """Run a search and return the result."""
    response = await client.get("/api/restaurants", params=filters, headers=build_auth_header(token))
    assert response.status_code == 200, response.text
    return response.json()


def get_dishes(result: dict[str, Any]) -> list[dict[str, Any]]:
    """Every dish shown in a result."""
    return [dish for restaurant in result["restaurants"] for dish in restaurant["matching_dishes"]]


@pytest.mark.anyio
async def test_intent_1_spicy_under_300_in_30_minutes(client: httpx.AsyncClient, create_token: CreateToken) -> None:
    token = await create_token("veg", ["peanut"], "Bengaluru")
    result = await search(client, token, query="spicy", max_price=300, max_eta_minutes=30, limit=10)
    dishes = get_dishes(result)
    assert dishes
    for dish in dishes:
        assert dish["veg_type"] == "veg"
        assert "peanut" not in dish["allergens"]
        assert dish["spice_level"] >= 3
        assert dish["price"] <= 300
        assert dish["eta_minutes"] <= 30


@pytest.mark.anyio
async def test_t5_missing_restaurant_is_not_swapped(client: httpx.AsyncClient, create_token: CreateToken) -> None:
    result = await search(client, await create_token("nonveg", ["peanut"], "Bengaluru"), query="Spice House 7")
    assert result["restaurants"] == []
    assert "Nothing available" in result["filtered_note"]
    assert result["alternatives"]


@pytest.mark.anyio
async def test_restaurant_number_can_be_left_out(client: httpx.AsyncClient, create_token: CreateToken) -> None:
    result = await search(client, await create_token("nonveg"), query="medu vada from Chaat Hub")
    assert {restaurant["name"] for restaurant in result["restaurants"]} == {"Chaat Hub 1"}
    assert all(dish["name"].startswith("Medu Vada") for dish in result["restaurants"][0]["matching_dishes"])


@pytest.mark.anyio
async def test_t6_chinese_with_soy_allergy_offers_other_food(
    client: httpx.AsyncClient, create_token: CreateToken
) -> None:
    result = await search(client, await create_token("veg", ["soy"], "Pune"), query="chinese food")
    assert result["restaurants"] == []
    assert "soy" in result["filtered_note"]
    assert result["alternatives"]
    assert all("soy" not in dish["allergens"] for dish in result["alternatives"])


@pytest.mark.anyio
async def test_t4_biryani_is_not_found_by_restaurant_name(client: httpx.AsyncClient, create_token: CreateToken) -> None:
    result = await search(client, await create_token(city="Bengaluru"), query="biryani")
    assert result["restaurants"] == []


@pytest.mark.anyio
async def test_t8_dessert_over_budget_is_not_offered(client: httpx.AsyncClient, create_token: CreateToken) -> None:
    result = await search(client, await create_token(city="Hyderabad"), query="dessert", max_price=150)
    assert result["restaurants"] == result["alternatives"] == []
    assert "higher budget" in result["filtered_note"]


@pytest.mark.anyio
async def test_restaurant_can_be_found_by_name(client: httpx.AsyncClient, create_token: CreateToken) -> None:
    result = await search(client, await create_token(city="Bengaluru"), query="Dosa Junction 7")
    assert [restaurant["id"] for restaurant in result["restaurants"]] == ["R007"]
    assert result["restaurants"][0]["cuisine"] == "Desserts"
    assert "every other restaurant" not in str(result)


@pytest.mark.anyio
async def test_t2_closed_restaurant_is_named_but_not_offered(
    client: httpx.AsyncClient, create_token: CreateToken
) -> None:
    result = await search(client, await create_token(city="Bengaluru"), query="Spice Junction 13")
    assert result["restaurants"] == []
    assert "Closed now: Spice Junction 13." in result["filtered_note"]


@pytest.mark.anyio
async def test_other_city_is_for_browsing_only(client: httpx.AsyncClient, create_token: CreateToken) -> None:
    result = await search(client, await create_token(city="Pune"), query="biryani", city="mumbai")
    assert result["restaurants"][0]["eta_minutes"] is None
    assert "outside your delivery area" in result["filtered_note"]
