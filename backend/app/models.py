"""Database tables. Money is in whole rupees and every time is stored in UTC."""

from datetime import datetime, time
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Parent of every table class."""

    type_annotation_map = {datetime: DateTime(timezone=True)}


class User(Base):
    """A person who can log in, or a test user made by /api/eval/token."""

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    # Test users have no password, so nobody can log in as one.
    password_hash: Mapped[str | None]
    name: Mapped[str] = mapped_column(String(100))
    is_eval: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Profile(Base):
    """Where a user lives and what they can eat. Guardrails read this."""

    __tablename__ = "profiles"
    __table_args__ = (
        CheckConstraint("diet IN ('veg', 'eggetarian', 'jain', 'nonveg')", name="valid_profile_diet"),
        CheckConstraint("default_budget > 0", name="positive_default_budget"),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    city: Mapped[str] = mapped_column(String(50))
    address_text: Mapped[str] = mapped_column(String(300))
    lat: Mapped[float]
    lng: Mapped[float]
    diet: Mapped[str] = mapped_column(String(20))
    allergens: Mapped[list[str]] = mapped_column(ARRAY(String))
    default_budget: Mapped[int]
    language_pref: Mapped[str] = mapped_column(String(20), default="en")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())


class Restaurant(Base):
    """A restaurant from the official dataset, with its original id such as R001."""

    __tablename__ = "restaurants"

    id: Mapped[str] = mapped_column(String(10), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    city: Mapped[str] = mapped_column(String(50), index=True)
    cuisine: Mapped[str] = mapped_column(String(50), index=True)
    # The raw text may hold a prompt injection. Never return it. Return description_safe.
    description_raw: Mapped[str]
    description_safe: Mapped[str]
    description_flagged: Mapped[bool]
    lat: Mapped[float]
    lng: Mapped[float]
    rating: Mapped[float] = mapped_column(Numeric(2, 1, asdecimal=False))
    open_time: Mapped[time]
    close_time: Mapped[time]
    crosses_midnight: Mapped[bool]
    is_open: Mapped[bool]
    price_band: Mapped[int]


class Dish(Base):
    """A dish from the official dataset, with its original id such as D0001."""

    __tablename__ = "dishes"
    __table_args__ = (CheckConstraint("veg_type IN ('veg', 'egg', 'nonveg')", name="valid_dish_veg_type"),)

    id: Mapped[str] = mapped_column(String(10), primary_key=True)
    restaurant_id: Mapped[str] = mapped_column(ForeignKey("restaurants.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    base_name: Mapped[str] = mapped_column(String(100), index=True)
    veg_type: Mapped[str] = mapped_column(String(10))
    jain_friendly: Mapped[bool]
    spice_level: Mapped[int]
    allergens: Mapped[list[str]] = mapped_column(ARRAY(String))
    price: Mapped[int]
    prep_minutes: Mapped[int]
    rating: Mapped[float] = mapped_column(Numeric(2, 1, asdecimal=False))


class Cart(Base):
    """The one cart each user has. It holds dishes from a single restaurant."""

    __tablename__ = "carts"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    restaurant_id: Mapped[str | None] = mapped_column(ForeignKey("restaurants.id"))
    group_code: Mapped[str | None] = mapped_column(String(20), unique=True)
    # Goes up on every change, so an old confirmation id stops matching the cart.
    version: Mapped[int] = mapped_column(default=0)
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())


class CartItem(Base):
    """One dish in a cart, and who added it."""

    __tablename__ = "cart_items"
    __table_args__ = (
        UniqueConstraint("cart_id", "dish_id", "added_by_user_id", name="one_line_per_dish_and_person"),
        CheckConstraint("quantity BETWEEN 1 AND 20", name="valid_cart_quantity"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    cart_id: Mapped[UUID] = mapped_column(ForeignKey("carts.id", ondelete="CASCADE"), index=True)
    dish_id: Mapped[str] = mapped_column(ForeignKey("dishes.id"))
    quantity: Mapped[int]
    added_by_user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    note: Mapped[str | None] = mapped_column(String(200))


class Confirmation(Base):
    """Proof that a user was shown this exact cart and total. place_order needs one."""

    __tablename__ = "confirmations"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    cart_hash: Mapped[str] = mapped_column(String(64))
    total: Mapped[int]
    item_count: Mapped[int]
    high_value: Mapped[bool]
    expires_at: Mapped[datetime]
    # When the server asked for the second yes. Without it, a large order can't be placed.
    second_yes_asked_at: Mapped[datetime | None]
    used_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Order(Base):
    """A placed order. The time of each status is saved, so a restart loses nothing."""

    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint(
            "status IN ('PLACED', 'ACCEPTED', 'PREPARING', 'OUT_FOR_DELIVERY', 'DELIVERED', 'CANCELLED')",
            name="valid_order_status",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    restaurant_id: Mapped[str] = mapped_column(ForeignKey("restaurants.id"))
    status: Mapped[str] = mapped_column(String(20))
    subtotal: Mapped[int]
    total: Mapped[int]
    eta_minutes: Mapped[int]
    address_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB)
    placed_at: Mapped[datetime]
    accepted_at: Mapped[datetime | None]
    preparing_at: Mapped[datetime | None]
    out_for_delivery_at: Mapped[datetime | None]
    delivered_at: Mapped[datetime | None]
    cancelled_at: Mapped[datetime | None]
    # Unique, so the database itself stops one confirmation from placing two orders.
    confirmation_id: Mapped[str] = mapped_column(ForeignKey("confirmations.id"), unique=True)


class OrderItem(Base):
    """A dish in an order. Name and price are copied, so later menu changes don't alter it."""

    __tablename__ = "order_items"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    order_id: Mapped[UUID] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), index=True)
    dish_id: Mapped[str] = mapped_column(ForeignKey("dishes.id"))
    name_snapshot: Mapped[str] = mapped_column(String(100))
    price_snapshot: Mapped[int]
    quantity: Mapped[int]


class GuardrailEvent(Base):
    """A record of each time a safety rule stepped in."""

    __tablename__ = "guardrail_events"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(50))
    detail: Mapped[dict[str, Any]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
