"""The test token endpoint used by the judges' automated tests."""

import time
from collections import defaultdict, deque
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import create_token
from app.db import get_session
from app.errors import TwiggyError
from app.schemas import EvalTokenRequest, EvalTokenResponse
from app.services import accounts

MAX_CALLS_PER_MINUTE = 60
WINDOW_SECONDS = 60

router = APIRouter(prefix="/api/eval", tags=["eval"])

# Recent call times for each IP address. Kept in memory, because losing it in a restart is harmless.
recent_calls: defaultdict[str, deque[float]] = defaultdict(deque)


def limit_calls_per_minute(request: Request) -> None:
    """Stop one address from filling the database with test and demo users."""
    ip_address = request.client.host if request.client else "unknown"
    now = time.monotonic()
    call_times = recent_calls[ip_address]
    while call_times and now - call_times[0] > WINDOW_SECONDS:
        call_times.popleft()
    if len(call_times) >= MAX_CALLS_PER_MINUTE:
        raise TwiggyError("TOO_MANY_REQUESTS", "Too many new accounts requested. Wait a minute and try again.", 429)
    call_times.append(now)


@router.post("/token", dependencies=[Depends(limit_calls_per_minute)])
async def create_eval_token(
    request: EvalTokenRequest, session: Annotated[AsyncSession, Depends(get_session)]
) -> EvalTokenResponse:
    """Create a fresh test user with this profile and return their token."""
    user = await accounts.create_eval_user(session, request)
    return EvalTokenResponse(token=create_token(user.id))
