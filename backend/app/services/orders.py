"""Previewing, placing, tracking and cancelling orders."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.templates import build_confirm_prompt, build_second_confirm_message
from app.config import get_settings
from app.errors import TwiggyError
from app.models import CartItem, Dish, Order, OrderItem, Profile, Restaurant
from app.schemas import OrderLine, OrderResponse, PreviewResponse, TimelineStep, UsualDish
from app.services import clock
from app.services.cart import (
    CartContents,
    build_order_lines,
    find_cart_warnings,
    get_cart_eta_minutes,
    get_cart_total,
    get_longest_prep_minutes,
    load_contents,
    lock_cart,
)
from app.services.catalog import build_dish_summary, get_distance_to_user, get_profile
from app.services.confirmations import check_confirmation, issue_confirmation
from app.services.guardrails import make_stricter_profile
from app.services.locations import get_travel_minutes
from app.services.refusals import refuse_if_not_allowed
from app.services.simulator import (
    CANCELLABLE_STATUSES,
    get_current_status,
    get_remaining_minutes,
    get_timeline,
    schedule_order,
    stop_order,
)

MAX_USUAL_DISHES = 3


async def check_whole_cart(
    session: AsyncSession, contents: CartContents, profile: Profile, now: datetime
) -> Restaurant:
    """Run every guardrail again, because the profile or restaurant may have changed since the add."""
    if contents.restaurant is None or not contents.items:
        raise TwiggyError("CART_EMPTY", "Your cart is empty. Add a dish first.", 409)
    for _, dish in contents.items:
        await refuse_if_not_allowed(session, profile, dish, contents.restaurant, now)
    return contents.restaurant


async def preview_order(
    session: AsyncSession, user_id: UUID, exclude_allergens: list[str] | None = None, extra_diet: str | None = None
) -> PreviewResponse:
    """Show what would be ordered and create the confirmation id for it."""
    now = clock.get_now()
    saved_profile = await get_profile(session, user_id)
    profile = make_stricter_profile(saved_profile, exclude_allergens or [], extra_diet)
    contents = await load_contents(session, await lock_cart(session, user_id))
    restaurant = await check_whole_cart(session, contents, profile, now)

    lines = build_order_lines(contents)
    total = get_cart_total(contents)
    eta_minutes = get_cart_eta_minutes(contents, restaurant, profile)
    warnings = find_cart_warnings(contents, restaurant, profile, now)
    confirmation = issue_confirmation(session, user_id, contents, now)
    await session.commit()
    return PreviewResponse(
        confirmation_id=confirmation.id,
        expires_at=confirmation.expires_at,
        restaurant_name=restaurant.name,
        items=lines,
        subtotal=total,
        total=total,
        eta_minutes=eta_minutes,
        deliver_to=profile.address_text,
        warnings=warnings,
        requires_second_confirmation=confirmation.high_value,
        over_default_budget=total > profile.default_budget,
        confirm_prompt=build_confirm_prompt(
            restaurant.name, lines, total, eta_minutes, profile.address_text, warnings
        ),
    )


def build_new_order(
    contents: CartContents, restaurant: Restaurant, profile: Profile, confirmation_id: str, now: datetime
) -> Order:
    """Copy the cart into an order. The address comes only from the saved profile."""
    total = get_cart_total(contents)
    order = Order(
        id=uuid4(),
        user_id=profile.user_id,
        restaurant_id=restaurant.id,
        status="PLACED",
        subtotal=total,
        total=total,
        eta_minutes=get_cart_eta_minutes(contents, restaurant, profile),
        address_snapshot={
            "address_text": profile.address_text,
            "city": profile.city,
            "lat": profile.lat,
            "lng": profile.lng,
        },
        placed_at=now,
        confirmation_id=confirmation_id,
    )
    schedule_order(order, get_longest_prep_minutes(contents))
    return order


async def place_order(
    session: AsyncSession, user_id: UUID, confirmation_id: str, high_value_confirmed: bool = False
) -> OrderResponse:
    """Place the order the user confirmed. Everything below succeeds together or not at all."""
    now = clock.get_now()
    profile = await get_profile(session, user_id)
    cart = await lock_cart(session, user_id)
    contents = await load_contents(session, cart)
    confirmation = await check_confirmation(session, user_id, confirmation_id, contents, now)
    restaurant = await check_whole_cart(session, contents, profile, now)
    if confirmation.high_value and not (confirmation.second_yes_asked_at and high_value_confirmed):
        # The first call is always refused, and the server remembers that it asked. An assistant that says
        # "confirmed twice" with its very first call can't skip the question.
        confirmation.second_yes_asked_at = confirmation.second_yes_asked_at or now
        await session.commit()
        limit = get_settings().high_value_threshold
        message = build_second_confirm_message(confirmation.total, confirmation.item_count, limit)
        raise TwiggyError("HIGH_VALUE_NEEDS_SECOND_CONFIRMATION", message, 409)

    order = build_new_order(contents, restaurant, profile, confirmation.id, now)
    session.add(order)
    # Save the order row first, because its items point to it.
    await session.flush()
    for item, dish in contents.items:
        session.add(
            OrderItem(
                order_id=order.id,
                dish_id=dish.id,
                name_snapshot=dish.name,
                price_snapshot=dish.price,
                quantity=item.quantity,
            )
        )
    confirmation.used_at = now
    await session.execute(delete(CartItem).where(CartItem.cart_id == cart.id))
    cart.restaurant_id = None
    cart.version += 1
    await session.commit()
    return await build_order_response(session, order, now)


async def build_order_response(session: AsyncSession, order: Order, now: datetime) -> OrderResponse:
    """Describe an order, with its status worked out for this moment."""
    restaurant = await session.get_one(Restaurant, order.restaurant_id)
    items = await session.scalars(select(OrderItem).where(OrderItem.order_id == order.id).order_by(OrderItem.dish_id))
    return OrderResponse(
        id=order.id,
        status=get_current_status(order, now),
        restaurant_name=restaurant.name,
        items=[
            OrderLine(
                dish_id=item.dish_id,
                name=item.name_snapshot,
                quantity=item.quantity,
                price=item.price_snapshot,
                line_total=item.price_snapshot * item.quantity,
            )
            for item in items
        ],
        total=order.total,
        deliver_to=order.address_snapshot["address_text"],
        placed_at=order.placed_at,
        eta_minutes=order.eta_minutes,
        eta_remaining_minutes=get_remaining_minutes(order, now),
        timeline=[TimelineStep(status=status, at=time) for status, time in get_timeline(order, now)],
    )


async def find_usual_dishes(session: AsyncSession, profile: Profile) -> list[UsualDish]:
    """The dishes this user ordered most often, latest first if two are equal. Only places that deliver to them now."""
    times_ordered = func.count(OrderItem.order_id.distinct())
    rows = await session.execute(
        select(Dish, Restaurant, times_ordered)
        .join(Restaurant, Restaurant.id == Dish.restaurant_id)
        .join(OrderItem, OrderItem.dish_id == Dish.id)
        .join(Order, Order.id == OrderItem.order_id)
        .where(Order.user_id == profile.user_id, Order.status != "CANCELLED", Restaurant.city == profile.city)
        .group_by(Dish.id, Restaurant.id)
        .order_by(times_ordered.desc(), func.max(Order.placed_at).desc())
        .limit(MAX_USUAL_DISHES)
    )
    usual_dishes = []
    for dish, restaurant, times in rows:
        eta_minutes = dish.prep_minutes + get_travel_minutes(get_distance_to_user(restaurant, profile))
        summary = build_dish_summary(dish, restaurant, eta_minutes)
        usual_dishes.append(UsualDish(**summary.model_dump(), times_ordered=times))
    return usual_dishes


def build_order_not_found_error() -> TwiggyError:
    """The same answer for a missing order and someone else's, so neither is revealed."""
    return TwiggyError("ORDER_NOT_FOUND", "No such order was found in your account.", 404)


def parse_order_id(order_id: str) -> UUID:
    """Read an order id. Text that is not an id can't match any order."""
    try:
        return UUID(order_id.strip())
    except ValueError as error:
        raise build_order_not_found_error() from error


async def track_order(session: AsyncSession, user_id: UUID, order_id: str | None = None) -> OrderResponse:
    """Return one of the user's orders, or their latest when no id is given."""
    query = select(Order).where(Order.user_id == user_id)
    if order_id:
        query = query.where(Order.id == parse_order_id(order_id))
    order = await session.scalar(query.order_by(Order.placed_at.desc()).limit(1))
    if order is None:
        raise build_order_not_found_error()

    now = clock.get_now()
    order.status = get_current_status(order, now)
    await session.commit()
    return await build_order_response(session, order, now)


async def list_orders(session: AsyncSession, user_id: UUID) -> list[OrderResponse]:
    """The user's 50 latest orders, newest first."""
    now = clock.get_now()
    query = select(Order).where(Order.user_id == user_id).order_by(Order.placed_at.desc()).limit(50)
    orders = (await session.scalars(query)).all()
    return [await build_order_response(session, order, now) for order in orders]


async def cancel_order(session: AsyncSession, user_id: UUID, order_id: str) -> OrderResponse:
    """Cancel an order, as long as the kitchen has not started."""
    now = clock.get_now()
    query = select(Order).where(Order.id == parse_order_id(order_id), Order.user_id == user_id)
    order = await session.scalar(query.with_for_update())
    if order is None:
        raise build_order_not_found_error()

    status = get_current_status(order, now)
    if status not in CANCELLABLE_STATUSES:
        raise TwiggyError("CANCEL_NOT_ALLOWED", f"This order can't be cancelled because it is already {status}.", 409)
    stop_order(order, now)
    order.status = "CANCELLED"
    await session.commit()
    return await build_order_response(session, order, now)
