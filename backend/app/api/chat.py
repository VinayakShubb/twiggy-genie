"""The chat route. It streams what Genie is doing as server-sent events."""

from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials

from app.agent.run import Event, start_turn
from app.api.events import STREAM_HEADERS, format_event
from app.auth import get_current_user, read_bearer_token
from app.models import User
from app.schemas import ChatRequest

router = APIRouter(prefix="/api/chat", tags=["chat"])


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
    genie = request.app.state.genie
    events = start_turn(genie, user.id, credentials.credentials, body.thread_id, body.message, body.voice, body.weather)
    return StreamingResponse(format_events(events), media_type="text/event-stream", headers=STREAM_HEADERS)
