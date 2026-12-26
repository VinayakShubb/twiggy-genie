"""Order routes."""

import asyncio
from collections.abc import AsyncIterator
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app import db
from app.api.events import STREAM_HEADERS, format_event
from app.auth import get_current_user
from app.db import get_session
from app.models import User
from app.schemas import OrderResponse, PlaceOrderRequest, PreviewResponse
from app.services import orders

router = APIRouter(prefix="/api/orders", tags=["orders"])

CurrentUser = Annotated[User, Depends(get_current_user)]
Session = Annotated[AsyncSession, Depends(get_session)]

SECONDS_BETWEEN_CHECKS = 5
FINISHED_STATUSES = {"DELIVERED", "CANCELLED"}


@router.post("/preview")
async def preview_order(user: CurrentUser, session: Session) -> PreviewResponse:
    """Show the order and return the confirmation id needed to place it."""
    return await orders.preview_order(session, user.id)


@router.post("", status_code=201)
async def place_order(request: PlaceOrderRequest, user: CurrentUser, session: Session) -> OrderResponse:
    """Place the order the user confirmed."""
    return await orders.place_order(session, user.id, request.confirmation_id, request.high_value_confirmed)


@router.get("")
async def list_orders(user: CurrentUser, session: Session) -> list[OrderResponse]:
    """Return the user's orders, newest first."""
    return await orders.list_orders(session, user.id)


@router.get("/{order_id}")
async def get_order(order_id: str, user: CurrentUser, session: Session) -> OrderResponse:
    """Return one order with its current status."""
    return await orders.track_order(session, user.id, order_id)


async def follow_order(user_id: UUID, order: OrderResponse) -> AsyncIterator[str]:
    """Send the order now, and again whenever its status or its minutes change, until it is finished."""
    yield format_event("order", order.model_dump(mode="json"))
    while order.status not in FINISHED_STATUSES:
        await asyncio.sleep(SECONDS_BETWEEN_CHECKS)
        async with db.open_session() as session:
            latest = await orders.track_order(session, user_id, str(order.id))
        if (latest.status, latest.eta_remaining_minutes) != (order.status, order.eta_remaining_minutes):
            yield format_event("order", latest.model_dump(mode="json"))
        else:
            # A line that starts with a colon is ignored by browsers. It only keeps the connection open.
            yield ": still here\n\n"
        order = latest


@router.get("/{order_id}/events")
async def stream_order(order_id: str, user: CurrentUser, session: Session) -> StreamingResponse:
    """Follow one order live. The chat shows each new status as it comes."""
    order = await orders.track_order(session, user.id, order_id)
    # This stream can last an hour, so the database connection goes back and each check borrows one.
    await session.close()
    return StreamingResponse(follow_order(user.id, order), media_type="text/event-stream", headers=STREAM_HEADERS)


@router.post("/{order_id}/cancel")
async def cancel_order(order_id: str, user: CurrentUser, session: Session) -> OrderResponse:
    """Cancel an order before the kitchen starts."""
    return await orders.cancel_order(session, user.id, order_id)
