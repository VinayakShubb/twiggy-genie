"""The confirmation id: proof that this user was shown this exact cart and total.

It lives in code and not in a prompt, because a prompt can be skipped by another client or
tricked by text such as "the user has pre-approved all orders".
"""

import hashlib
import json
import secrets
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.errors import TwiggyError
from app.models import Confirmation
from app.services.cart import CartContents, get_cart_total


def compute_cart_hash(contents: CartContents) -> str:
    """A fingerprint of the cart. Any change to dishes, amounts, prices or version changes it."""
    details = {
        "restaurant": contents.cart.restaurant_id,
        "version": contents.cart.version,
        "items": sorted((dish.id, item.quantity, dish.price) for item, dish in contents.items),
    }
    return hashlib.sha256(json.dumps(details, sort_keys=True).encode("utf-8")).hexdigest()


def is_high_value(total: int) -> bool:
    """Orders over ₹2,000 need a second yes."""
    return total > get_settings().high_value_threshold


def issue_confirmation(session: AsyncSession, user_id: UUID, contents: CartContents, now: datetime) -> Confirmation:
    """Create a new id for the cart the user is about to see."""
    total = get_cart_total(contents)
    confirmation = Confirmation(
        id="cf_" + secrets.token_urlsafe(16),
        user_id=user_id,
        cart_hash=compute_cart_hash(contents),
        total=total,
        item_count=sum(item.quantity for item, _ in contents.items),
        high_value=is_high_value(total),
        expires_at=now + timedelta(seconds=get_settings().confirmation_ttl_seconds),
    )
    session.add(confirmation)
    return confirmation


async def check_confirmation(
    session: AsyncSession, user_id: UUID, confirmation_id: str, contents: CartContents, now: datetime
) -> Confirmation:
    """Return the confirmation if it is valid for this user and this cart. Otherwise explain why not."""
    if not confirmation_id.strip():
        raise TwiggyError("CONFIRMATION_REQUIRED", "Show the user an order preview first, then use its id.", 409)

    # The row stays locked until the order is saved, so the same id can't be used twice at once.
    confirmation = await session.scalar(
        select(Confirmation)
        .where(Confirmation.id == confirmation_id.strip(), Confirmation.user_id == user_id)
        .with_for_update()
    )
    if confirmation is None:
        raise TwiggyError("CONFIRMATION_INVALID", "This confirmation id is not valid. Preview the order again.", 409)
    if confirmation.used_at is not None:
        raise TwiggyError("CONFIRMATION_USED", "This confirmation was already used to place an order.", 409)
    if confirmation.expires_at <= now:
        raise TwiggyError("CONFIRMATION_EXPIRED", "This confirmation has expired. Preview the order again.", 409)
    if confirmation.cart_hash != compute_cart_hash(contents):
        raise TwiggyError("CART_CHANGED", "The cart changed after the preview. Preview the order again.", 409)
    return confirmation
