"""Turns search words such as "spicy veg biryani under 300, no peanuts" into filters."""

import re
from dataclasses import dataclass, field

# Words that say nothing about which dish is wanted. "thi" is "this", because get_words removes the last "s".
IGNORED_WORDS = set(
    "a an the some something anything any and or with for from of in to me my i am want get order please "
    "food dish meal item option good nice best top tasty cheap quick fast hot fresh near nearby deliver "
    "arrive that rs inr rupee restaurant place breakfast lunch dinner snack show find give bring have has suggest "
    "recommend available open now night midnight tonight time late at thi right still hour moment serving "
    "what which is are you can some more hungry people person office family".split()
)

SPICY_WORDS = {"spicy"}
MILD_WORDS = {"mild", "light"}
DESSERT_WORDS = {"dessert", "sweet"}
VEG_WORDS = {"veg", "vegetarian", "veggie"}
JAIN_WORDS = {"jain"}
KNOWN_WORDS = SPICY_WORDS | MILD_WORDS | DESSERT_WORDS | VEG_WORDS | JAIN_WORDS

# How people name an allergen when they say "no ..." or "...-free".
ALLERGEN_WORDS: dict[str, set[str]] = {
    "peanut": {"peanut"},
    # "No nuts" could mean either kind, so both are left out.
    "nut": {"tree_nut", "peanut"},
    "dairy": {"dairy"},
    "milk": {"dairy"},
    "gluten": {"gluten"},
    "soy": {"soy"},
    "egg": {"egg"},
    "shellfish": {"shellfish"},
}

NON_VEG = re.compile(r"\bnon[\s-]?veg(?:etarian)?\b")
UNWANTED_FOOD = re.compile(r"\b(?:no|without)\s+(\w+)|\b(\w+)[\s-]free\b")
DELIVERY_TIME = re.compile(r"\b(?:(?:in|within|under)\s+)?(\d+)\s*min(?:ute)?s?\b")
PRICE_LIMIT = re.compile(r"\b(?:under|below|within|upto|up to|less than)\s*(?:₹|rs\.?|inr)?\s*(\d+)")


@dataclass
class QueryMeaning:
    """The filters hidden in a search text."""

    # Every one of these must appear in the dish name or cuisine.
    words: set[str] = field(default_factory=set)
    cuisines: set[str] = field(default_factory=set)
    veg_only: bool = False
    jain_only: bool = False
    spice_min: int = 0
    spice_max: int = 5


@dataclass
class SplitQuery:
    """A search text with its limits taken out."""

    words: set[str]
    unwanted_allergens: set[str]
    max_price: int | None
    max_eta_minutes: int | None


def get_words(text: str) -> set[str]:
    """Lower-case words without a plural "s", so "Biryanis" matches "Biryani"."""
    words = set()
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        is_plural = len(word) > 3 and word.endswith("s") and not word.endswith("ss")
        words.add(word[:-1] if is_plural else word)
    return words


def split_query(query: str) -> SplitQuery:
    """Take out "no peanuts", "in 30 minutes" and "under 300", then return the words that are left.

    Without this, "no peanuts" would look for peanuts and "under 300" would be ignored.
    """
    text = NON_VEG.sub(" ", query.lower())

    unwanted_allergens: set[str] = set()
    for match in UNWANTED_FOOD.finditer(text):
        for word in get_words(match.group(1) or match.group(2)):
            unwanted_allergens |= ALLERGEN_WORDS.get(word, set())
    text = UNWANTED_FOOD.sub(" ", text)

    # Time goes before price, because "under 30 minutes" is not a price.
    time_match = DELIVERY_TIME.search(text)
    text = DELIVERY_TIME.sub(" ", text)
    price_match = PRICE_LIMIT.search(text)
    text = PRICE_LIMIT.sub(" ", text)

    return SplitQuery(
        words=get_words(text),
        unwanted_allergens=unwanted_allergens,
        max_price=int(price_match.group(1)) if price_match else None,
        max_eta_minutes=int(time_match.group(1)) if time_match else None,
    )


def understand_words(words: set[str]) -> QueryMeaning:
    """Turn known words into filters and keep the rest as words to match."""
    meaning = QueryMeaning(words=words - KNOWN_WORDS - IGNORED_WORDS)
    if words & SPICY_WORDS:
        meaning.spice_min = 3
    if words & MILD_WORDS:
        meaning.spice_max = 1
    if "light" in words:
        meaning.cuisines = {"Healthy", "South Indian"}
    if words & DESSERT_WORDS:
        meaning.cuisines = {"Desserts"}
    meaning.veg_only = bool(words & VEG_WORDS)
    meaning.jain_only = bool(words & JAIN_WORDS)
    return meaning
