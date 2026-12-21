"""Restaurant and menu routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.db import get_session
from app.models import User
from app.schemas import MenuResponse, SearchFilters, SearchResponse
from app.services import catalog, search

router = APIRouter(prefix="/api/restaurants", tags=["restaurants"])


@router.get("")
async def search_restaurants(
    filters: Annotated[SearchFilters, Query()],
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> SearchResponse:
    """Find restaurants and dishes that fit the filters and this user's diet and allergens."""
    return await search.search_restaurants(session, user.id, filters)


@router.get("/{restaurant_id}/menu")
async def get_menu(
    restaurant_id: str,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MenuResponse:
    """Return one restaurant's menu, marked for this user's diet and allergens."""
    return await catalog.get_menu(session, user.id, restaurant_id)
