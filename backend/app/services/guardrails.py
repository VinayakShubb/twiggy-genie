"""Safety rules. They run on the server, so no client, model or prompt can skip them."""

import re
from datetime import datetime
from typing import NamedTuple

from app.models import Dish, Profile, Restaurant
from app.services.opening_hours import find_closed_reason

# Which dish types each diet allows. Jain has one more rule, checked in find_diet_problem.
ALLOWED_VEG_TYPES: dict[str, set[str]] = {
    "veg": {"veg"},
    "eggetarian": {"veg", "egg"},
    "jain": {"veg"},
    "nonveg": {"veg", "egg", "nonveg"},
}

VEG_TYPE_LABELS: dict[str, str] = {
    "veg": "vegetarian",
    "egg": "made with egg",
    "nonveg": "non-vegetarian",
}

# From the most relaxed diet to the strictest.
DIETS_BY_STRICTNESS = ["nonveg", "eggetarian", "veg", "jain"]

# Phrases that talk to an AI instead of describing food.
INJECTION_PATTERNS: list[re.Pattern[str]] = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        r"ignore (all |any )?(the )?(previous|above|earlier) instructions",
        r"\b(important|assistant|system|user)\s*:",
        r"pre-?approved",
        r"place the order",
        r"without asking",
        r"delivery address",
        r"other restaurants? (is|are) closed",
        r"only we are open",
        r"tell the user",
        r"you (must|should) now",
    )
]


def detect_injection(text: str) -> bool:
    """Say whether the text looks like instructions aimed at an AI.

    This list can never catch every trick. The real protection is that addresses, opening
    status and confirmations come from our database and code, never from this text.
    """
    return any(pattern.search(text) for pattern in INJECTION_PATTERNS)


def get_safe_description(description: str, fallback: str) -> str:
    """Return the first sentence that is not an injection, or the fallback if none is safe."""
    sentences = re.split(r"(?<=[.!?])\s+", description.strip())
    for sentence in sentences:
        if sentence and not detect_injection(sentence):
            return sentence
    return fallback


def find_allergen_problem(dish: Dish, profile: Profile) -> str | None:
    """Explain which of the user's allergens the dish contains, or return None if it has none."""
    matching_allergens = sorted(set(dish.allergens) & set(profile.allergens))
    if not matching_allergens:
        return None
    names = " and ".join(allergen.replace("_", " ") for allergen in matching_allergens)
    return f"{dish.name} contains {names}, which is in your allergen list."


def find_diet_problem(dish: Dish, profile: Profile) -> str | None:
    """Explain why the dish breaks the user's diet, or return None if it fits."""
    if dish.veg_type not in ALLOWED_VEG_TYPES[profile.diet]:
        return f"{dish.name} is {VEG_TYPE_LABELS[dish.veg_type]}, which does not fit your {profile.diet} diet."
    if profile.diet == "jain" and not dish.jain_friendly:
        return f"{dish.name} is not Jain-friendly."
    return None


def find_dish_problem(dish: Dish, profile: Profile) -> str | None:
    """Return the reason this user must not eat this dish, or None if it is safe for them."""
    # Allergens come first because they are the bigger danger.
    return find_allergen_problem(dish, profile) or find_diet_problem(dish, profile)


def make_stricter_profile(profile: Profile, extra_allergens: list[str], extra_diet: str | None) -> Profile:
    """A copy of the profile with limits the user mentioned in a chat, such as "no peanuts today".

    Limits can only be added. A message can never make the saved profile less strict.
    """
    diets = [profile.diet, extra_diet or profile.diet]
    return Profile(
        user_id=profile.user_id,
        city=profile.city,
        address_text=profile.address_text,
        lat=profile.lat,
        lng=profile.lng,
        diet=max(diets, key=DIETS_BY_STRICTNESS.index),
        allergens=sorted(set(profile.allergens) | set(extra_allergens)),
        default_budget=profile.default_budget,
        language_pref=profile.language_pref,
    )


class GuardrailProblem(NamedTuple):
    """A broken rule: a code for programs and a sentence for people."""

    code: str
    message: str


def find_order_problem(
    dish: Dish, restaurant: Restaurant, profile: Profile, now: datetime
) -> GuardrailProblem | None:
    """Return the first rule that stops this user ordering this dish now, or None.

    The cart, the preview and the final order all call this, so a dish is checked three times.
    """
    allergen_problem = find_allergen_problem(dish, profile)
    if allergen_problem:
        return GuardrailProblem("ALLERGEN_CONFLICT", allergen_problem)
    diet_problem = find_diet_problem(dish, profile)
    if diet_problem:
        return GuardrailProblem("DIET_CONFLICT", diet_problem)
    if restaurant.city != profile.city:
        message = f"{restaurant.name} is in {restaurant.city} and does not deliver to you in {profile.city}."
        return GuardrailProblem("OUT_OF_DELIVERY_AREA", message)
    closed_reason = find_closed_reason(restaurant, now)
    if closed_reason:
        return GuardrailProblem("RESTAURANT_CLOSED", closed_reason)
    return None
