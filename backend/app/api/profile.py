"""Routes for the logged-in user's own details."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.db import get_session
from app.models import Profile, User
from app.schemas import MeResponse, ProfileRequest, ProfileResponse, UserResponse, WeatherResponse
from app.services import accounts, weather

router = APIRouter(prefix="/api/me", tags=["profile"])


@router.get("")
async def get_me(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MeResponse:
    """Return the logged-in user and their profile."""
    profile = await session.get(Profile, user.id)
    return MeResponse(
        user=UserResponse.model_validate(user),
        profile=ProfileResponse.model_validate(profile) if profile else None,
    )


@router.get("/weather")
async def get_my_weather(
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> WeatherResponse | None:
    """Return the weather in the user's city, or nothing if it isn't known right now."""
    profile = await session.get(Profile, user.id)
    return await weather.get_weather(profile.city) if profile else None


@router.put("/profile")
async def save_profile(
    request: ProfileRequest,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ProfileResponse:
    """Save the user's address, diet, allergens and budget."""
    return ProfileResponse.model_validate(await accounts.save_profile(session, user, request))
