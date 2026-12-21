"""Health check, called every 5 minutes to keep the free server and database awake."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.schemas import HealthResponse

router = APIRouter(tags=["health"])


# HEAD is allowed too, because uptime monitors often use it.
@router.api_route("/health", methods=["GET", "HEAD"])
async def check_health(session: Annotated[AsyncSession, Depends(get_session)]) -> HealthResponse:
    """Run a tiny query, which proves the database is reachable."""
    await session.execute(text("SELECT 1"))
    return HealthResponse(status="ok")
