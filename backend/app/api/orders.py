"""Order routes."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.db import get_session
from app.models import User
from app.schemas import OrderResponse, PlaceOrderRequest, PreviewResponse
from app.services import orders

router = APIRouter(prefix="/api/orders", tags=["orders"])

CurrentUser = Annotated[User, Depends(get_current_user)]
Session = Annotated[AsyncSession, Depends(get_session)]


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


@router.post("/{order_id}/cancel")
async def cancel_order(order_id: str, user: CurrentUser, session: Session) -> OrderResponse:
    """Cancel an order before the kitchen starts."""
    return await orders.cancel_order(session, user.id, order_id)
