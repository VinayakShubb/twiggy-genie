"""Checks the model's own words before the user sees them.

The model may talk about taste and mood. Prices, times, allergies and order status must come from our data, so a
sentence that mentions them is dropped. The templates add those facts instead.
"""

import re

from app.agent.dish_names import DISH_NAMES

HELP_TEXT = "I can find food, fill your cart, and track or cancel an order. What would you like to eat?"

ONLY_CODE_MAY_SAY = re.compile(
    r"[\d₹%]|\b(rupees?|rs|hundred|thousand|minutes?|mins?|discounts?|coupons?"
    r"|allerg\w*|\w+[- ]free|safe\w*|contains?|added|cart|placed|ordered|cancelled|confirmed|your order|being \w+|prepar(?:ed|ing)|on (?:its|the|your) way|deliver\w*|arriv\w*"
    r"|closed|(?:is|are) open|shall i|should i)\b",
    re.IGNORECASE,
)
ALL_DISH_NAMES = [name.lower() for name in DISH_NAMES.split(", ")]


def names_missing_dish(sentence: str, allowed_names: list[str]) -> bool:
    """Whether the sentence names one of Twiggy's dishes that is not on offer right now."""
    allowed = " | ".join(allowed_names).lower()
    return any(name in sentence.lower() and name not in allowed for name in ALL_DISH_NAMES)


def keep_checked_sentences(text: str | None, allowed_names: list[str], allow_questions: bool = False) -> str | None:
    """Keep the sentences that pass every check. None means nothing was left."""
    sentences = re.split(r"(?<=[.!?])\s+", re.sub(r"\s*[—–]\s*|\s+-\s+", ", ", text or "").strip())
    kept = [
        sentence
        for sentence in sentences
        if sentence
        and not ONLY_CODE_MAY_SAY.search(sentence)
        and not names_missing_dish(sentence, allowed_names)
        and (allow_questions or not sentence.endswith("?"))
    ]
    return " ".join(kept) or None
