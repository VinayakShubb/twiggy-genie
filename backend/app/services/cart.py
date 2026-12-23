"""The user's cart. Every change goes through the guardrails."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import TwiggyError
from app.models import Cart, CartItem, Dish, Profile, Restaurant
from app.schemas import CartResponse, OrderLine
from app.services import clock
from app.services.catalog import get_distance_to_user, get_profile
from app.services.guardrails import find_dish_problem, make_stricter_profile
from app.services.locations import get_travel_minutes
from app.services.opening_hours import find_closed_reason, find_hours_warning, is_open_now
from app.services.refusals import refuse_if_not_allowed

MIN_QUANTITY = 1
MAX_QUANTITY = 20


@dataclass
class CartContents:
    """A cart with everything needed to price it and check it."""

    cart: Cart
    # None when the cart is empty.
    restaurant: Restaurant | None
    items: list[tuple[CartItem, Dish]]


async def lock_cart(session: AsyncSession, user_id: UUID) -> Cart:
    """Get the user's cart, creating it if needed, and hold it until this request finishes.

    The lock makes two requests at the same moment wait for each other. Without it, one could
    change the cart while the other is placing the order.
    """
    new_cart = insert(Cart).values(id=uuid4(), user_id=user_id, version=0)
    await session.execute(new_cart.on_conflict_do_nothing(index_elements=[Cart.user_id]))
    return (await session.scalars(select(Cart).where(Cart.user_id == user_id).with_for_update())).one()


async def load_contents(session: AsyncSession, cart: Cart) -> CartContents:
    """Load the dishes and the restaurant of a cart."""
    rows = await session.execute(
        select(CartItem, Dish).join(Dish, CartItem.dish_id == Dish.id).where(CartItem.cart_id == cart.id).order_by(Dish.id)
    )
    restaurant = await session.get(Restaurant, cart.restaurant_id) if cart.restaurant_id else None
    return CartContents(cart=cart, restaurant=restaurant, items=[(item, dish) for item, dish in rows])


def build_order_lines(contents: CartContents) -> list[OrderLine]:
    """Turn cart items into priced lines."""
    return [
        OrderLine(
            dish_id=dish.id,
            name=dish.name,
            quantity=item.quantity,
            price=dish.price,
            line_total=dish.price * item.quantity,
        )
        for item, dish in contents.items
    ]


def get_cart_total(contents: CartContents) -> int:
    """Total in rupees. Twiggy charges no delivery fee or tax."""
    return sum(dish.price * item.quantity for item, dish in contents.items)


def get_longest_prep_minutes(contents: CartContents) -> int:
    """The kitchen cooks everything together, so the slowest dish decides."""
    return max(dish.prep_minutes for _, dish in contents.items)


def get_cart_eta_minutes(contents: CartContents, restaurant: Restaurant, profile: Profile) -> int:
    """Delivery time: the slowest dish plus the travel time."""
    travel_minutes = get_travel_minutes(get_distance_to_user(restaurant, profile))
    return get_longest_prep_minutes(contents) + travel_minutes


def find_cart_warnings(contents: CartContents, restaurant: Restaurant, profile: Profile, now: datetime) -> list[str]:
    """Things the user should know that do not block the order."""
    warnings = []
    hours_warning = find_hours_warning(restaurant, now)
    if hours_warning:
        warnings.append(hours_warning)
    total = get_cart_total(contents)
    if total > profile.default_budget:
        warnings.append(f"The total of ₹{total} is over your usual budget of ₹{profile.default_budget}.")
    return warnings


def find_blocking_warnings(
    contents: CartContents, restaurant: Restaurant, profile: Profile, now: datetime
) -> list[str]:
    """Problems that appeared after the dish was added, such as a new allergy in the profile."""
    problems = [find_dish_problem(dish, profile) for _, dish in contents.items]
    problems.append(find_closed_reason(restaurant, now))
    return [problem for problem in problems if problem]


async def build_cart_response(session: AsyncSession, cart: Cart, profile: Profile) -> CartResponse:
    """Describe the cart for the client."""
    contents = await load_contents(session, cart)
    restaurant = contents.restaurant
    if restaurant is None:
        return CartResponse()
    now = clock.get_now()
    warnings = find_blocking_warnings(contents, restaurant, profile, now)
    return CartResponse(
        restaurant_id=restaurant.id,
        restaurant_name=restaurant.name,
        open_now=is_open_now(restaurant, now),
        items=build_order_lines(contents),
        subtotal=get_cart_total(contents),
        eta_minutes=get_cart_eta_minutes(contents, restaurant, profile),
        warnings=warnings + find_cart_warnings(contents, restaurant, profile, now),
    )


async def finish_change(session: AsyncSession, cart: Cart, profile: Profile) -> CartResponse:
    """Save a cart change. The new version number makes every earlier confirmation id useless."""
    cart.version += 1
    await session.flush()
    has_items = await session.scalar(select(CartItem.id).where(CartItem.cart_id == cart.id).limit(1))
    if has_items is None:
        cart.restaurant_id = None
    await session.commit()
    return await build_cart_response(session, cart, profile)


def check_quantity(quantity: int) -> None:
    """Refuse amounts outside the limits."""
    if not MIN_QUANTITY <= quantity <= MAX_QUANTITY:
        raise TwiggyError("INVALID_QUANTITY", f"You can order {MIN_QUANTITY} to {MAX_QUANTITY} of a dish.", 422)


async def find_dish(session: AsyncSession, dish_id: str) -> tuple[Dish, Restaurant]:
    """Load a dish and its restaurant by the dish id."""
    dish = await session.get(Dish, dish_id.strip().upper())
    if dish is None:
        raise TwiggyError("DISH_NOT_FOUND", f"There is no dish with the id {dish_id}.", 404)
    return dish, await session.get_one(Restaurant, dish.restaurant_id)


async def find_cart_item(session: AsyncSession, cart: Cart, user_id: UUID, dish_id: str) -> CartItem | None:
    """Find this user's line for a dish."""
    return await session.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish_id.strip().upper(),
            CartItem.added_by_user_id == user_id,
        )
    )


async def check_single_restaurant(session: AsyncSession, cart: Cart, restaurant: Restaurant) -> None:
    """A cart holds dishes from one restaurant, because one rider picks up the order."""
    if cart.restaurant_id in (None, restaurant.id):
        return
    current_restaurant = await session.get_one(Restaurant, cart.restaurant_id)
    message = f"Your cart has dishes from {current_restaurant.name}. Clear it before ordering from {restaurant.name}."
    raise TwiggyError("CART_HAS_OTHER_RESTAURANT", message, 409)


async def view_cart(session: AsyncSession, user_id: UUID) -> CartResponse:
    """Return the cart without changing it."""
    profile = await get_profile(session, user_id)
    cart = await session.scalar(select(Cart).where(Cart.user_id == user_id))
    if cart is None:
        return CartResponse()
    return await build_cart_response(session, cart, profile)


async def add_dish(
    session: AsyncSession,
    user_id: UUID,
    dish_id: str,
    quantity: int = 1,
    exclude_allergens: list[str] | None = None,
    extra_diet: str | None = None,
) -> CartResponse:
    """Add a dish, or more of it. Unsafe dishes are refused with safe alternatives."""
    check_quantity(quantity)
    saved_profile = await get_profile(session, user_id)
    profile = make_stricter_profile(saved_profile, exclude_allergens or [], extra_diet)
    dish, restaurant = await find_dish(session, dish_id)
    await refuse_if_not_allowed(session, profile, dish, restaurant, clock.get_now())

    cart = await lock_cart(session, user_id)
    await check_single_restaurant(session, cart, restaurant)
    item = await find_cart_item(session, cart, user_id, dish.id)
    if item is None:
        session.add(CartItem(cart_id=cart.id, dish_id=dish.id, quantity=quantity, added_by_user_id=user_id))
    else:
        check_quantity(item.quantity + quantity)
        item.quantity += quantity
    cart.restaurant_id = restaurant.id
    return await finish_change(session, cart, profile)


async def update_quantity(session: AsyncSession, user_id: UUID, dish_id: str, quantity: int) -> CartResponse:
    """Set a new quantity for a dish in the cart. 0 removes it."""
    profile = await get_profile(session, user_id)
    if quantity != 0:
        check_quantity(quantity)
        dish, restaurant = await find_dish(session, dish_id)
        await refuse_if_not_allowed(session, profile, dish, restaurant, clock.get_now())

    cart = await lock_cart(session, user_id)
    item = await find_cart_item(session, cart, user_id, dish_id)
    if item is None:
        raise TwiggyError("DISH_NOT_IN_CART", f"The dish {dish_id} is not in your cart.", 404)
    if quantity == 0:
        await session.delete(item)
    else:
        item.quantity = quantity
    return await finish_change(session, cart, profile)


async def remove_dish(session: AsyncSession, user_id: UUID, dish_id: str) -> CartResponse:
    """Take a dish out of the cart."""
    return await update_quantity(session, user_id, dish_id, 0)


async def clear_cart(session: AsyncSession, user_id: UUID) -> CartResponse:
    """Empty the cart."""
    profile = await get_profile(session, user_id)
    cart = await lock_cart(session, user_id)
    await session.execute(delete(CartItem).where(CartItem.cart_id == cart.id))
    return await finish_change(session, cart, profile)
