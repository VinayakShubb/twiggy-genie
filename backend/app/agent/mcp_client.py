"""Genie's own MCP client. Genie orders through /mcp exactly like any outside assistant.

This uses the official mcp package. The usual LangChain adapter needs an older version of it,
which would break our server.
"""

import json
from collections.abc import Awaitable, Callable
from typing import Any
from uuid import uuid4

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from app.config import get_settings

ToolCaller = Callable[..., Awaitable[dict[str, Any]]]
EmitEvent = Callable[[str, dict[str, Any]], None]

TOOL_TIMEOUT_SECONDS = 30


def create_http_client(token: str) -> httpx2.AsyncClient:
    """A web client that is logged in as the user. Tests replace this one function."""
    return httpx2.AsyncClient(headers={"Authorization": f"Bearer {token}"}, timeout=TOOL_TIMEOUT_SECONDS)


def build_tool_caller(token: str, emit: EmitEvent) -> ToolCaller:
    """Return a function that calls one MCP tool as this user and shows the call in the chat."""

    async def call_tool(name: str, **arguments: Any) -> dict[str, Any]:
        """Call a tool and return its result as a dictionary."""
        arguments = {key: value for key, value in arguments.items() if value not in (None, [])}
        call_id = uuid4().hex[:8]
        emit("tool_call", {"id": call_id, "name": name, "arguments": arguments})
        async with (
            create_http_client(token) as http_client,
            Client(streamable_http_client(get_settings().own_mcp_url, http_client=http_client)) as client,
        ):
            response = await client.call_tool(name, arguments)
        if response.structured_content is None:
            raise RuntimeError(f"The tool {name} returned no result.")
        result = response.structured_content
        emit("tool_result", {"id": call_id, "name": name, "ok": result["ok"], "result": result})
        if result.get("cart") is not None:
            emit("cart", result["cart"])
        return result

    return call_tool


def shorten_dishes_for_model(dishes: list[dict[str, Any]]) -> str:
    """Keep only what helps to choose a dish. Descriptions are left out because they are untrusted text."""
    lines = [
        {
            "dish_id": dish["id"],
            "name": dish["name"],
            "restaurant": dish["restaurant_name"],
            "price": dish["price"],
            "spice": dish["spice_level"],
            "rating": dish["rating"],
            "minutes": dish["eta_minutes"],
        }
        for dish in dishes
    ]
    return json.dumps(lines, separators=(",", ":"))
