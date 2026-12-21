"""Cart routes."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.db import get_session
from app.models import User
from app.schemas import AddToCartRequest, CartResponse, UpdateCartRequest
from app.services import cart

router = APIRouter(prefix="/api/cart", tags=["cart"])

CurrentUser = Annotated[User, Depends(get_current_user)]
Session = Annotated[AsyncSession, Depends(get_session)]


@router.get("")
async def view_cart(user: CurrentUser, session: Session) -> CartResponse:
    """Return the cart."""
    return await cart.view_cart(session, user.id)


@router.post("/items")
async def add_dish(request: AddToCartRequest, user: CurrentUser, session: Session) -> CartResponse:
    """Add a dish to the cart."""
    return await cart.add_dish(session, user.id, request.dish_id, request.quantity)


@router.patch("/items/{dish_id}")
async def update_quantity(
    dish_id: str, request: UpdateCartRequest, user: CurrentUser, session: Session
) -> CartResponse:
    """Change how many of a dish are in the cart."""
    return await cart.update_quantity(session, user.id, dish_id, request.quantity)


@router.delete("/items/{dish_id}")
async def remove_dish(dish_id: str, user: CurrentUser, session: Session) -> CartResponse:
    """Take a dish out of the cart."""
    return await cart.remove_dish(session, user.id, dish_id)


@router.delete("")
async def clear_cart(user: CurrentUser, session: Session) -> CartResponse:
    """Empty the cart."""
    return await cart.clear_cart(session, user.id)
