"""Signup, login and demo routes."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.eval import limit_calls_per_minute
from app.auth import create_token
from app.db import get_session
from app.models import User
from app.schemas import AuthResponse, LoginRequest, SignupRequest, UserResponse
from app.services import accounts

router = APIRouter(prefix="/api/auth", tags=["auth"])


def build_auth_response(user: User) -> AuthResponse:
    """A new token plus the user's public details."""
    return AuthResponse(token=create_token(user.id), user=UserResponse.model_validate(user))


@router.post("/signup", status_code=201)
async def sign_up(request: SignupRequest, session: Annotated[AsyncSession, Depends(get_session)]) -> AuthResponse:
    """Open an account and log in."""
    return build_auth_response(await accounts.sign_up(session, request))


@router.post("/login")
async def log_in(request: LoginRequest, session: Annotated[AsyncSession, Depends(get_session)]) -> AuthResponse:
    """Log in with email and password."""
    return build_auth_response(await accounts.log_in(session, request))


@router.post("/demo", status_code=201, dependencies=[Depends(limit_calls_per_minute)])
async def start_demo(session: Annotated[AsyncSession, Depends(get_session)]) -> AuthResponse:
    """Log in to a new demo account, with no email or password."""
    return build_auth_response(await accounts.create_demo_user(session))
