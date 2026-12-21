"""Passwords, login tokens, and finding out who is calling."""

from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import UUID

import bcrypt
import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from mcp.server.auth.provider import AccessToken
from sqlalchemy.ext.asyncio import AsyncSession

from app import db
from app.config import get_settings
from app.errors import TwiggyError
from app.models import User

TOKEN_ALGORITHM = "HS256"
MCP_SCOPE = "orders"

read_bearer_token = HTTPBearer(auto_error=False, description="Token from login, signup or /api/eval/token")


def hash_password(password: str) -> str:
    """Hash a password with a random salt. The real password is never stored."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("ascii")


def is_correct_password(password: str, password_hash: str) -> bool:
    """Check a password against its stored hash."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("ascii"))
    except ValueError:
        # bcrypt refuses passwords over 72 bytes, and no account can have one.
        return False


def create_token(user_id: UUID) -> str:
    """Make a signed token that says who the user is. The same token works for REST and MCP."""
    settings = get_settings()
    now = datetime.now(UTC)
    claims = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expires_minutes),
    }
    return jwt.encode(claims, settings.jwt_secret, algorithm=TOKEN_ALGORITHM)


def read_user_id(token: str) -> UUID | None:
    """Return the user id if the token is genuine and has not expired."""
    try:
        claims = jwt.decode(
            token,
            get_settings().jwt_secret,
            algorithms=[TOKEN_ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
        return UUID(claims["sub"])
    except (jwt.InvalidTokenError, ValueError):
        return None


async def find_user_by_token(session: AsyncSession, token: str) -> User | None:
    """Return the token's user, or None if the token is bad or the user no longer exists."""
    user_id = read_user_id(token)
    if user_id is None:
        return None
    return await session.get(User, user_id)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(read_bearer_token)],
    session: Annotated[AsyncSession, Depends(db.get_session)],
) -> User:
    """FastAPI dependency for every route that needs a logged-in user."""
    user = await find_user_by_token(session, credentials.credentials) if credentials else None
    if user is None:
        raise TwiggyError("NOT_AUTHENTICATED", "Please log in again. Your token is missing or expired.", 401)
    return user


class McpTokenVerifier:
    """Lets the MCP server accept the same tokens as the REST API."""

    async def verify_token(self, token: str) -> AccessToken | None:
        """Return the caller's identity. None makes the MCP library answer 401."""
        async with db.open_session() as session:
            user = await find_user_by_token(session, token)
        if user is None:
            return None
        return AccessToken(token=token, client_id=str(user.id), scopes=[MCP_SCOPE])
