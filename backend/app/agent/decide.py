"""Ask or act: plain rules that decide when Genie needs a question. No model is involved."""

import re
from typing import Any

from app.agent.state import Intent
from app.services.refusals import get_dish_type
from app.services.search_text import IGNORED_WORDS, get_words, split_query

POSITIONS = {
    "first": 0, "1st": 0, "1": 0, "pehla": 0, "second": 1, "2nd": 1, "2": 1, "dusra": 1, "third": 2, "3rd": 2, "3": 2,
    "fourth": 3, "4th": 3, "4": 3, "fifth": 4, "5th": 4, "5": 4, "last": -1,
}  # fmt: skip
FILLER_WORDS = IGNORED_WORDS | {"one", "it", "item", "number", "take", "wala", "let", "go", "yes", "ll"}


def has_food_words(search_text: str | None) -> bool:
    """Whether the text says anything about food. "Something nice" does not."""
    return bool(search_text) and bool(split_query(search_text).words - IGNORED_WORDS)


def is_too_vague(intent: Intent) -> bool:
    """True when a food request gives nothing at all to search for."""
    clues = [
        has_food_words(intent.search_text),
        intent.restaurant_name,
        intent.max_total,
        intent.max_eta_minutes,
        intent.spice,
        intent.surprise_me,
        intent.stated_diet,
        intent.stated_allergens,
    ]
    return not any(clues)


def find_question(intent: Intent, already_asked: bool) -> str | None:
    """The one question worth asking before searching, or None to go ahead.

    Ask only when there is no safe default, or a wrong guess would change what the user pays.
    Never ask twice in a row.
    """
    if already_asked:
        return None
    if is_too_vague(intent):
        return "Happy to help! Are you in the mood for something spicy, something light, or a dessert?"
    if intent.is_large_group and intent.quantity is None:
        return "Sounds like a big order! How many portions do you need?"
    return None


def find_matching_dishes(words: str | None, dishes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The dishes that "the second one" or "the paneer" could mean. Each dish needs a name."""
    if not words:
        return []
    for word in re.findall(r"[a-z0-9]+", words.lower()):
        position = POSITIONS.get(word)
        if position is not None and position < len(dishes):
            return [dishes[position]]
    wanted_words = get_words(words) - FILLER_WORDS
    if not wanted_words:
        return []
    named = [dish for dish in dishes if wanted_words <= get_words(dish["name"])]
    # "The dessert" names a kind of dish and not a dish.
    return named or [dish for dish in dishes if get_dish_type(dish["name"]) in wanted_words]


def find_picked_position(message: str, dishes: list[dict[str, Any]]) -> str | None:
    """The number of the dish if the message only picks one from the list, such as "the second one please"."""
    words = [word for word in re.findall(r"[a-z0-9]+", message.lower()) if word not in FILLER_WORDS]
    if len(words) == 1 and words[0] in POSITIONS:
        matches = find_matching_dishes(words[0], dishes)
    else:
        matches = find_matching_dishes(" ".join(words), dishes) if not POSITIONS.keys() & set(words) else []
    return str(dishes.index(matches[0]) + 1) if len(matches) == 1 else None
