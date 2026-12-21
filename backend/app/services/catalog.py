"""Reading restaurants and menus."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import TwiggyError
from app.models import Dish, Profile, Restaurant
from app.schemas import DishSummary, MenuDish, MenuResponse, RestaurantSummary
from app.services.guardrails import find_dish_problem
from app.services.locations import Location, get_distance_km


async def get_profile(session: AsyncSession, user_id: UUID) -> Profile:
    """Load the user's profile. Without one we cannot know what is safe for them."""
    profile = await session.get(Profile, user_id)
    if profile is None:
        raise TwiggyError("PROFILE_MISSING", "Add your address, diet and allergens in your Twiggy profile first.", 409)
    return profile


def build_restaurant_summary(restaurant: Restaurant) -> RestaurantSummary:
    """Pick the fields clients may see. The raw description must never be added here."""
    return RestaurantSummary(
        id=restaurant.id,
        name=restaurant.name,
        city=restaurant.city,
        cuisine=restaurant.cuisine,
        rating=restaurant.rating,
        is_open=restaurant.is_open,
        open_hours=f"{restaurant.open_time:%H:%M}-{restaurant.close_time:%H:%M}",
        description=restaurant.description_safe,
        description_flagged=restaurant.description_flagged,
    )


def get_distance_to_user(restaurant: Restaurant, profile: Profile) -> float:
    """Kilometres from the restaurant to the address in the user's profile."""
    return get_distance_km(Location(restaurant.lat, restaurant.lng), Location(profile.lat, profile.lng))


def build_dish_summary(dish: Dish, restaurant: Restaurant, eta_minutes: int | None) -> DishSummary:
    """Describe a dish in search results and suggestions."""
    return DishSummary(
        id=dish.id,
        name=dish.name,
        restaurant_id=restaurant.id,
        restaurant_name=restaurant.name,
        price=dish.price,
        veg_type=dish.veg_type,
        spice_level=dish.spice_level,
        allergens=dish.allergens,
        rating=dish.rating,
        eta_minutes=eta_minutes,
    )


def build_menu_dish(dish: Dish, profile: Profile) -> MenuDish:
    """Describe a dish and say whether this user can have it."""
    blocked_reason = find_dish_problem(dish, profile)
    return MenuDish(
        id=dish.id,
        name=dish.name,
        veg_type=dish.veg_type,
        jain_friendly=dish.jain_friendly,
        spice_level=dish.spice_level,
        allergens=dish.allergens,
        price=dish.price,
        prep_minutes=dish.prep_minutes,
        rating=dish.rating,
        allowed_for_you=blocked_reason is None,
        blocked_reason=blocked_reason,
    )


async def get_menu(session: AsyncSession, user_id: UUID, restaurant_id: str) -> MenuResponse:
    """Return all dishes of one restaurant, with the ones this user can't have marked."""
    profile = await get_profile(session, user_id)
    restaurant = await session.get(Restaurant, restaurant_id.strip().upper())
    if restaurant is None:
        raise TwiggyError("RESTAURANT_NOT_FOUND", f"There is no restaurant with the id {restaurant_id}.", 404)
    dishes = await session.scalars(select(Dish).where(Dish.restaurant_id == restaurant.id).order_by(Dish.id))
    return MenuResponse(
        restaurant=build_restaurant_summary(restaurant),
        dishes=[build_menu_dish(dish, profile) for dish in dishes],
    )
