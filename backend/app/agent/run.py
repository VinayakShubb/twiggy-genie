"""Runs one chat turn and hands out its events while it works."""

import asyncio
import logging
from collections.abc import AsyncIterator
from typing import Any
from uuid import UUID

from langgraph.graph.state import CompiledStateGraph

from app.agent.mcp_client import build_tool_caller
from app.agent.state import ChatContext
from app.errors import TwiggyError

logger = logging.getLogger(__name__)

Event = tuple[str, dict[str, Any]]

# Chats that are being answered right now. Two turns at once could work on the same cart.
busy_chats: set[str] = set()
# Python may drop a running task that nothing points to, so they are kept here.
running_turns: set[asyncio.Task[None]] = set()

FAILURE_TEXT = "Sorry, something went wrong on my side. Please check your cart and orders, then try again."


def start_turn(graph: CompiledStateGraph, user_id: UUID, token: str, thread_id: str, message: str) -> AsyncIterator[Event]:
    """Begin a turn and return its events. The turn finishes even if the user closes the page."""
    # The user id is part of the key, so nobody can open another person's chat by guessing its id.
    chat_key = f"{user_id}:{thread_id}"
    if chat_key in busy_chats:
        raise TwiggyError("CHAT_BUSY", "Genie is still answering your last message.", 409)
    busy_chats.add(chat_key)

    events: asyncio.Queue[Event | None] = asyncio.Queue()

    def emit(name: str, details: dict[str, Any]) -> None:
        """Send one event to the page."""
        events.put_nowait((name, details))

    async def run() -> None:
        """Walk through the graph once."""
        try:
            context = ChatContext(call_tool=build_tool_caller(token, emit), emit=emit)
            settings = {"configurable": {"thread_id": chat_key}}
            await graph.ainvoke({"message": message}, settings, context=context, durability="exit")
        except Exception:
            # The page is already receiving events, so the error is logged here and explained in the chat.
            logger.exception("A chat turn failed.")
            emit("error", {"message": FAILURE_TEXT})
        finally:
            busy_chats.discard(chat_key)
            emit("done", {})
            events.put_nowait(None)

    task = asyncio.create_task(run())
    running_turns.add(task)
    task.add_done_callback(running_turns.discard)
    return read_events(events)


async def read_events(events: "asyncio.Queue[Event | None]") -> AsyncIterator[Event]:
    """Hand out events until the turn ends."""
    while (event := await events.get()) is not None:
        yield event
