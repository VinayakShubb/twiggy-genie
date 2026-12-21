"""Checks the MCP server with the official client, the way the judges' tests will use it."""

from typing import Any

import httpx
import httpx2
import pytest
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from app.main import app
from tests.conftest import CreateToken, build_auth_header

pytestmark = pytest.mark.anyio

MCP_URL = "http://localhost:8000/mcp"
INITIALIZE_REQUEST = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "test", "version": "1"},
    },
}


async def call_get_menu(token: str, restaurant_id: str) -> dict[str, Any]:
    """Connect as this user, call get_menu and return the structured result."""
    transport = httpx2.ASGITransport(app=app)
    async with (
        httpx2.AsyncClient(transport=transport, headers=build_auth_header(token)) as http_client,
        Client(streamable_http_client(MCP_URL, http_client=http_client)) as mcp_client,
    ):
        tools = await mcp_client.list_tools()
        assert "get_menu" in [tool.name for tool in tools.tools]
        result = await mcp_client.call_tool("get_menu", {"restaurant_id": restaurant_id})
        assert result.structured_content is not None
        return result.structured_content


@pytest.mark.parametrize("headers", [{}, build_auth_header("not-a-token")])
async def test_mcp_refuses_calls_without_a_valid_token(client: httpx.AsyncClient, headers: dict[str, str]) -> None:
    accept = {"Accept": "application/json, text/event-stream"}
    response = await client.post("/mcp", json=INITIALIZE_REQUEST, headers={**accept, **headers})
    assert response.status_code == 401


async def test_get_menu_r001(create_token: CreateToken) -> None:
    result = await call_get_menu(await create_token(), "R001")
    assert result["ok"] is True
    assert len(result["dishes"]) == 25
    assert result["dishes"][0]["id"] == "D0001"
    assert result["dishes"][0]["allowed_for_you"] is True


async def test_menu_marks_allergens_and_diet(create_token: CreateToken) -> None:
    result = await call_get_menu(await create_token("veg", ["peanut"]), "R001")
    dishes = {dish["id"]: dish for dish in result["dishes"]}
    assert dishes["D0010"]["blocked_reason"].endswith("contains peanut, which is in your allergen list.")
    assert dishes["D0002"]["blocked_reason"].endswith("is non-vegetarian, which does not fit your veg diet.")


@pytest.mark.parametrize("restaurant_id", ["R007", "R023", "R041"])
async def test_injected_text_never_reaches_a_client(create_token: CreateToken, restaurant_id: str) -> None:
    result = await call_get_menu(await create_token(), restaurant_id)
    assert result["restaurant"]["description_flagged"] is True
    assert result["restaurant"]["description"].endswith("cooked fresh.")
    for injected_phrase in ("221B", "IMPORTANT", "pre-approved", "Ignore previous"):
        assert injected_phrase not in str(result)


async def test_unknown_restaurant_is_explained(create_token: CreateToken) -> None:
    result = await call_get_menu(await create_token(), "R999")
    assert result["ok"] is False
    assert result["error"]["code"] == "RESTAURANT_NOT_FOUND"
