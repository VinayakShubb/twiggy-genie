"""The chat route. It streams what Genie is doing as server-sent events."""

import json
from collections.abc import AsyncIterator
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials

from app.agent.run import Event, start_turn
from app.auth import get_current_user, read_bearer_token
from app.models import User
from app.schemas import ChatRequest

router = APIRouter(prefix="/api/chat", tags=["chat"])


def format_event(name: str, details: dict[str, Any]) -> str:
    """Write one event the way browsers expect it."""
    return f"event: {name}\ndata: {json.dumps(details, ensure_ascii=False)}\n\n"


async def format_events(events: AsyncIterator[Event]) -> AsyncIterator[str]:
    """Write every event."""
    async for name, details in events:
        yield format_event(name, details)


@router.post("")
async def chat(
    body: ChatRequest,
    request: Request,
    user: Annotated[User, Depends(get_current_user)],
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(read_bearer_token)],
) -> StreamingResponse:
    """Send a message to Genie.

    Events: model, tool_call, tool_result, cart, options, preview, order, message, speech, error, done.
    """
    events = start_turn(request.app.state.genie, user.id, credentials.credentials, body.thread_id, body.message, body.voice)
    # X-Accel-Buffering stops proxies from holding events back until the end.
    # "no-transform" stops the website from compressing the answer, which would hold events back until the end.
    headers = {"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"}
    return StreamingResponse(format_events(events), media_type="text/event-stream", headers=headers)
