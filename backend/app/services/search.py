"""Finding restaurants and dishes that fit both the request and the user."""

from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Dish, Profile, Restaurant
from app.schemas import DishSummary, RestaurantResult, SearchFilters, SearchResponse
from app.services import clock
from app.services.catalog import build_dish_summary, get_distance_to_user, get_profile
from app.services.guardrails import find_dish_problem, make_stricter_profile
from app.services.locations import get_travel_minutes
from app.services.opening_hours import find_closed_reason, is_open_now
from app.services.refusals import (
    find_alternatives,
    find_closest_dishes,
    find_top_dishes,
    record_injections_ignored,
)
from app.services.search_text import QueryMeaning, get_words, split_query, understand_words

MAX_DISHES_PER_RESTAURANT = 3
# In the ranking, this many minutes of waiting cost a restaurant one rating point.
MINUTES_WORTH_ONE_STAR = 20


@dataclass
class DishMatch:
    """A dish, its restaurant and its delivery time."""

    dish: Dish
    restaurant: Restaurant
    # Both are None when the user browses a city we can't deliver to them from.
    distance_km: float | None
    eta_minutes: int | None


@dataclass
class SortedMatches:
    """Matching dishes, split into those we can show and those we must hide."""

    shown: list[DishMatch]
    hidden: list[DishMatch]
    hidden_reasons: Counter[str]
    closed_names: set[str]


async def load_city_dishes(session: AsyncSession, city: str, profile: Profile) -> list[DishMatch]:
    """Every dish in a city. That is only 500 rows, so filtering in Python stays quick and readable."""
    rows = await session.execute(select(Dish, Restaurant).join(Restaurant).where(Restaurant.city == city))
    dishes = []
    for dish, restaurant in rows:
        if city == profile.city:
            distance_km = get_distance_to_user(restaurant, profile)
            eta_minutes = dish.prep_minutes + get_travel_minutes(distance_km)
            dishes.append(DishMatch(dish, restaurant, distance_km, eta_minutes))
        else:
            dishes.append(DishMatch(dish, restaurant, None, None))
    return dishes


def find_named_restaurants(words: set[str], restaurants: list[Restaurant]) -> tuple[set[str], set[str]]:
    """Return the ids of restaurants asked for by name, and the words left over.

    A number must match if there is one, so "Spice House 7" never becomes "Dosa Junction 7".
    One word is not enough: "Biryani Express 31" sells desserts, so "biryani" must not find it.
    """
    for restaurant in restaurants:
        name_words = get_words(restaurant.name)
        if name_words <= words:
            return {restaurant.id}, words - name_words
    if not any(word.isdigit() for word in words):
        # People often leave the number out, as in "medu vada from Chaat Hub".
        for restaurant in restaurants:
            name_words = {word for word in get_words(restaurant.name) if not word.isdigit()}
            if len(name_words) >= 2 and name_words <= words:
                same_name = {other.id for other in restaurants if name_words <= get_words(other.name)}
                return same_name, words - name_words
    if len(words) >= 2:
        partly_named = {restaurant.id for restaurant in restaurants if words <= get_words(restaurant.name)}
        if partly_named:
            return partly_named, set()
    return set(), words


# Sizes that belong to a dish name, as in "Pani Puri (Special)".
VERSION_WORDS = {"regular", "large", "combo", "special"}


def matches_words(dish: Dish, restaurant: Restaurant, meaning: QueryMeaning) -> bool:
    """Compare the search words with the dish name and the real cuisine, never the restaurant name."""
    if meaning.cuisines and restaurant.cuisine not in meaning.cuisines:
        return False
    # "Pani puri special" names a version. "Something special" doesn't, so a version word alone matches nothing.
    dish_name = dish.name if meaning.words - VERSION_WORDS else dish.base_name
    return meaning.words <= get_words(f"{dish_name} {restaurant.cuisine}")


def keep_named_dish(words: set[str], dishes: list[DishMatch]) -> set[str]:
    """Keep only the dish name if extra words, as in "pani puri special fresh wala", make the search find nothing."""
    if any(words <= get_words(f"{match.dish.name} {match.restaurant.cuisine}") for match in dishes):
        return words
    named = [name for match in dishes if (name := get_words(match.dish.base_name)) <= words]
    return max(named, key=len, default=words)


def matches_filters(match: DishMatch, filters: SearchFilters, meaning: QueryMeaning) -> bool:
    """Check price, spice, rating, delivery time and the other plain filters."""
    dish, restaurant, eta_minutes = match.dish, match.restaurant, match.eta_minutes
    spice_min = max(filters.spice_min or 0, meaning.spice_min)
    spice_max = min(5 if filters.spice_max is None else filters.spice_max, meaning.spice_max)
    checks = [
        filters.cuisine is None or filters.cuisine.strip().lower() == restaurant.cuisine.lower(),
        dish.veg_type == "veg" or not (filters.veg_only or meaning.veg_only),
        dish.jain_friendly or not meaning.jain_only,
        filters.min_price is None or dish.price >= filters.min_price,
        filters.max_price is None or dish.price <= filters.max_price,
        filters.min_rating is None or restaurant.rating >= filters.min_rating,
        filters.max_eta_minutes is None or eta_minutes is None or eta_minutes <= filters.max_eta_minutes,
        spice_min <= dish.spice_level <= spice_max,
    ]
    return all(checks)


def get_hidden_reason(dish: Dish, profile: Profile, unwanted_allergens: set[str]) -> str | None:
    """Say briefly why a matching dish must be hidden from this user, or None if it is fine."""
    allergens = sorted(set(dish.allergens) & (set(profile.allergens) | unwanted_allergens))
    if allergens:
        return "contain " + " and ".join(allergen.replace("_", " ") for allergen in allergens)
    if find_dish_problem(dish, profile):
        return f"don't fit a {profile.diet} diet"
    return None


def sort_matches(
    matches: list[DishMatch], profile: Profile, unwanted_allergens: set[str], open_now_only: bool, now: datetime
) -> SortedMatches:
    """Separate dishes the user can order from closed restaurants and unsafe dishes."""
    result = SortedMatches(shown=[], hidden=[], hidden_reasons=Counter(), closed_names=set())
    for match in matches:
        restaurant = match.restaurant
        is_closed = find_closed_reason(restaurant, now) is not None
        hidden_reason = get_hidden_reason(match.dish, profile, unwanted_allergens)
        if is_closed or (open_now_only and not is_open_now(restaurant, now)):
            result.closed_names.add(restaurant.name)
        elif hidden_reason:
            result.hidden_reasons[hidden_reason] += 1
            result.hidden.append(match)
        else:
            result.shown.append(match)
    return result


def build_restaurant_result(matches: list[DishMatch], now: datetime) -> RestaurantResult:
    """Describe one restaurant with its best-rated matching dishes."""
    restaurant = matches[0].restaurant
    distance_km = matches[0].distance_km
    best_matches = sorted(matches, key=lambda match: (-match.dish.rating, match.dish.price))
    delivery_times = [match.eta_minutes for match in matches if match.eta_minutes is not None]
    return RestaurantResult(
        id=restaurant.id,
        name=restaurant.name,
        cuisine=restaurant.cuisine,
        rating=restaurant.rating,
        eta_minutes=min(delivery_times, default=None),
        distance_km=None if distance_km is None else round(distance_km, 1),
        open_now=is_open_now(restaurant, now),
        opens_at=f"{restaurant.open_time:%H:%M}",
        description=restaurant.description_safe,
        description_flagged=restaurant.description_flagged,
        matching_dishes=[
            build_dish_summary(match.dish, match.restaurant, match.eta_minutes)
            for match in best_matches[:MAX_DISHES_PER_RESTAURANT]
        ],
    )


def get_ranking_score(result: RestaurantResult) -> float:
    """A better rating is good, a longer wait is bad."""
    return result.rating - (result.eta_minutes or 0) / MINUTES_WORTH_ONE_STAR


def rank_restaurants(matches: list[DishMatch], now: datetime) -> list[RestaurantResult]:
    """Group dishes by restaurant and put the best restaurant first."""
    matches_by_restaurant: dict[str, list[DishMatch]] = {}
    for match in matches:
        matches_by_restaurant.setdefault(match.restaurant.id, []).append(match)
    results = [build_restaurant_result(group, now) for group in matches_by_restaurant.values()]
    # Inside its usual hours comes first, then the score.
    return sorted(results, key=lambda result: (result.open_now, get_ranking_score(result)), reverse=True)


def build_note(sorted_matches: SortedMatches) -> str:
    """Tell the user what was left out and why, so nothing disappears silently."""
    parts = []
    hidden_reasons = sorted_matches.hidden_reasons
    if hidden_reasons:
        reasons = ", ".join(f"{count} {reason}" for reason, count in hidden_reasons.most_common(3))
        parts.append(f"{hidden_reasons.total()} matching dishes hidden: {reasons}.")
    if sorted_matches.closed_names:
        parts.append(f"Closed now: {', '.join(sorted(sorted_matches.closed_names)[:3])}.")
    return " ".join(parts)


def get_lower_limit(first: int | None, second: int | None) -> int | None:
    """The stricter of two limits, where None means no limit."""
    limits = [limit for limit in (first, second) if limit is not None]
    return min(limits, default=None)


async def suggest_instead(
    session: AsyncSession,
    profile: Profile,
    words: set[str],
    hidden: list[DishMatch],
    unwanted_allergens: set[str],
    max_price: int | None,
) -> tuple[list[DishSummary], str | None]:
    """Find other dishes when a search is empty, and say what kind of suggestion they are."""
    if hidden:
        blocked = max(hidden, key=lambda match: match.dish.rating)
        stricter_profile = make_stricter_profile(profile, list(unwanted_allergens), None)
        similar = await find_alternatives(session, stricter_profile, blocked.dish, blocked.restaurant)
        within_budget = [dish for dish in similar if max_price is None or dish.price <= max_price]
        if within_budget:
            return within_budget, "blocked"
    closest = await find_closest_dishes(session, profile, words, unwanted_allergens, max_price)
    if closest:
        return closest, "blocked" if hidden else "closest"
    popular = await find_top_dishes(session, profile, unwanted_allergens, max_price)
    return popular, "popular" if popular else None


def find_lowest_price(
    dishes: list[DishMatch], filters: SearchFilters, meaning: QueryMeaning, profile: Profile, unwanted: set[str]
) -> int | None:
    """The cheapest safe dish that would match if there were no price limit."""
    no_price_limit = filters.model_copy(update={"max_price": None})
    prices = [
        match.dish.price
        for match in dishes
        if matches_words(match.dish, match.restaurant, meaning)
        and matches_filters(match, no_price_limit, meaning)
        and get_hidden_reason(match.dish, profile, unwanted) is None
    ]
    return min(prices, default=None)


async def search_restaurants(session: AsyncSession, user_id: UUID, filters: SearchFilters) -> SearchResponse:
    """Find restaurants with dishes that fit the filters and are safe for this user."""
    profile = make_stricter_profile(await get_profile(session, user_id), [], filters.extra_diet)
    now = clock.get_now()
    city = filters.city or profile.city
    all_dishes = await load_city_dishes(session, city, profile)

    query = split_query(filters.query or "")
    unwanted_allergens = query.unwanted_allergens | set(filters.exclude_allergens)
    max_price = get_lower_limit(filters.max_price, query.max_price)
    max_eta_minutes = get_lower_limit(filters.max_eta_minutes, query.max_eta_minutes)
    limits = {"max_price": max_price, "max_eta_minutes": max_eta_minutes, "min_price": filters.min_price or query.min_price}
    filters = filters.model_copy(update=limits)

    named_ids, other_words = find_named_restaurants(query.words, [match.restaurant for match in all_dishes])
    meaning = understand_words(other_words)
    meaning.words = keep_named_dish(meaning.words, all_dishes)
    matches = [
        match
        for match in all_dishes
        if (not named_ids or match.restaurant.id in named_ids)
        and matches_words(match.dish, match.restaurant, meaning)
        and matches_filters(match, filters, meaning)
    ]

    sorted_matches = sort_matches(matches, profile, unwanted_allergens, filters.open_now, now)
    results = rank_restaurants(sorted_matches.shown, now)[: filters.limit]
    note = build_note(sorted_matches)
    if city != profile.city:
        note += f" {city} is outside your delivery area, so this is for browsing only."
    if results:
        flagged_ids = [result.id for result in results if result.description_flagged]
        await record_injections_ignored(session, user_id, flagged_ids)
        return SearchResponse(restaurants=results, filtered_note=note.strip() or None)

    alternatives, kind = await suggest_instead(
        session, profile, meaning.words, sorted_matches.hidden, unwanted_allergens, max_price
    )
    note = f"Nothing available in {city} matches this request. {note}".strip()
    lowest_price = find_lowest_price(all_dishes, filters, meaning, profile, unwanted_allergens)
    if max_price and lowest_price and lowest_price > max_price:
        note += f" The cheapest match costs ₹{lowest_price}, so a higher budget would help."
    elif max_price and not alternatives:
        note += f" No dish that suits you costs ₹{max_price} or less, so a higher budget would help."
    return SearchResponse(filtered_note=note, alternatives=alternatives, alternatives_kind=kind)
