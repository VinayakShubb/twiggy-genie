"""What happens when a rule blocks a dish: record it, find safe alternatives, and explain."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import TwiggyError
from app.models import Dish, GuardrailEvent, Profile, Restaurant
from app.schemas import DishSummary
from app.services import clock
from app.services.catalog import build_dish_summary, get_distance_to_user
from app.services.guardrails import find_dish_problem, find_order_problem
from app.services.locations import get_travel_minutes
from app.services.opening_hours import find_closed_reason
from app.services.search_text import get_words

MAX_ALTERNATIVES = 3

# The first keyword found in a dish name decides its type, so "Masala Dosa" is a dosa, not a curry.
DISH_TYPE_KEYWORDS: list[tuple[str, str]] = [
    ("prawn", "seafood"),
    ("crab", "seafood"),
    ("fish", "seafood"),
    ("biryani", "rice"),
    ("rice", "rice"),
    ("khichdi", "rice"),
    ("dosa", "south indian"),
    ("idli", "south indian"),
    ("upma", "south indian"),
    ("vada pav", "snack"),
    ("vada", "south indian"),
    ("salad", "light"),
    ("bowl", "light"),
    ("sprouts", "light"),
    ("puri", "snack"),
    ("roll", "snack"),
    ("dabeli", "snack"),
    ("pav bhaji", "snack"),
    ("brownie", "dessert"),
    ("custard", "dessert"),
    ("jamun", "dessert"),
    ("chikki", "dessert"),
    ("rasmalai", "dessert"),
    ("paneer", "curry"),
    ("masala", "curry"),
    ("makhani", "curry"),
    ("chicken", "curry"),
    ("josh", "curry"),
    ("manchurian", "curry"),
]


def get_dish_type(base_name: str) -> str:
    """Group dishes into broad types, so a rice dish is replaced with another rice dish."""
    for keyword, dish_type in DISH_TYPE_KEYWORDS:
        if keyword in base_name.lower():
            return dish_type
    return "other"


async def load_safe_dishes(session: AsyncSession, profile: Profile) -> list[tuple[Dish, Restaurant]]:
    """Every dish in the user's city that they could order right now."""
    now = clock.get_now()
    rows = await session.execute(select(Dish, Restaurant).join(Restaurant).where(Restaurant.city == profile.city))
    return [
        (dish, restaurant)
        for dish, restaurant in rows
        if find_dish_problem(dish, profile) is None and find_closed_reason(restaurant, now) is None
    ]


def pick_different_dishes(ranked: list[tuple[Dish, Restaurant]], profile: Profile) -> list[DishSummary]:
    """Take the best few, but never two versions of the same dish."""
    suggestions: list[DishSummary] = []
    used_names: set[str] = set()
    for dish, restaurant in ranked:
        if len(suggestions) == MAX_ALTERNATIVES:
            break
        if dish.base_name in used_names:
            continue
        used_names.add(dish.base_name)
        eta_minutes = dish.prep_minutes + get_travel_minutes(get_distance_to_user(restaurant, profile))
        suggestions.append(build_dish_summary(dish, restaurant, eta_minutes))
    return suggestions


async def find_alternatives(
    session: AsyncSession, profile: Profile, blocked_dish: Dish, blocked_restaurant: Restaurant
) -> list[DishSummary]:
    """Safe dishes closest to the blocked one: same type, cuisine and restaurant first, then price."""
    wanted_type = get_dish_type(blocked_dish.base_name)

    def get_difference(option: tuple[Dish, Restaurant]) -> tuple[bool, bool, bool, int, float]:
        """Smaller is closer. False sorts before True."""
        dish, restaurant = option
        return (
            get_dish_type(dish.base_name) != wanted_type,
            restaurant.cuisine != blocked_restaurant.cuisine,
            restaurant.id != blocked_restaurant.id,
            abs(dish.price - blocked_dish.price),
            -dish.rating,
        )

    safe_dishes = await load_safe_dishes(session, profile)
    return pick_different_dishes(sorted(safe_dishes, key=get_difference), profile)


async def find_top_dishes(
    session: AsyncSession, profile: Profile, unwanted_allergens: set[str], max_price: int | None
) -> list[DishSummary]:
    """The best-rated safe dishes, for a search that found nothing."""
    options = [
        (dish, restaurant)
        for dish, restaurant in await load_safe_dishes(session, profile)
        if not set(dish.allergens) & unwanted_allergens and (max_price is None or dish.price <= max_price)
    ]
    ranked = sorted(options, key=lambda option: (-option[0].rating, option[0].price))
    return pick_different_dishes(ranked, profile)


async def find_closest_dishes(
    session: AsyncSession, profile: Profile, words: set[str], unwanted_allergens: set[str], max_price: int | None
) -> list[DishSummary]:
    """Safe dishes that share at least one word with the request, for a dish no restaurant here sells."""

    def count_shared_words(dish: Dish) -> int:
        """How much of the request this dish name covers."""
        return len(words & get_words(dish.base_name))

    options = [
        (dish, restaurant)
        for dish, restaurant in await load_safe_dishes(session, profile)
        if count_shared_words(dish)
        and not set(dish.allergens) & unwanted_allergens
        and (max_price is None or dish.price <= max_price)
    ]
    ranked = sorted(options, key=lambda option: (-count_shared_words(option[0]), -option[0].rating))
    return pick_different_dishes(ranked, profile)


async def record_injections_ignored(session: AsyncSession, user_id: UUID, restaurant_ids: list[str]) -> None:
    """Note that hidden instructions were removed before anyone saw them."""
    if not restaurant_ids:
        return
    for restaurant_id in restaurant_ids:
        event = GuardrailEvent(user_id=user_id, kind="injection_ignored", detail={"restaurant_id": restaurant_id})
        session.add(event)
    await session.commit()


async def refuse_if_not_allowed(
    session: AsyncSession, profile: Profile, dish: Dish, restaurant: Restaurant, now: datetime
) -> None:
    """Raise an error with safe alternatives if any rule blocks this dish for this user."""
    problem = find_order_problem(dish, restaurant, profile, now)
    if problem is None:
        return
    session.add(GuardrailEvent(user_id=profile.user_id, kind=problem.code.lower(), detail={"dish_id": dish.id}))
    # Save the event now, because the error below ends this request.
    await session.commit()
    alternatives = await find_alternatives(session, profile, dish, restaurant)
    raise TwiggyError(problem.code, problem.message, 409, alternatives)
