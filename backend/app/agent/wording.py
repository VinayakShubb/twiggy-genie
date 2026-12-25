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
# "A crunchy peanut topping" would be a dangerous mistake, so a model never speaks about these. Dish names are fine.
ALLERGEN_TALK = re.compile(r"\b(?:peanuts?|nuts?|nutty|almonds?|cashews?|pistachios?|walnuts?|dairy|milk|gluten|wheat|soy|eggs?|shellfish|prawns?|crab)\b")
# Fine for everybody else, but wrong for someone who avoids dairy.
DAIRY_TALK = re.compile(r"\b(?:milky|creamy|cream|butter|buttery|cheese|cheesy|ghee|curd|yogh?urt|paneer)\b")
# The same for someone who avoids shellfish: a dish without it doesn't taste of the sea.
SEA_TALK = re.compile(r"\b(?:sea|seafood|ocean|coastal)\b")
AVOIDED_TALK = {"dairy": DAIRY_TALK, "shellfish": SEA_TALK}
ALL_DISH_NAMES = [name.lower() for name in DISH_NAMES.split(", ")]


def names_missing_dish(sentence: str, allowed_names: list[str]) -> bool:
    """Whether the sentence names one of Twiggy's dishes that is not on offer right now."""
    allowed = " | ".join(allowed_names).lower()
    return any(name in sentence.lower() and name not in allowed for name in ALL_DISH_NAMES)


def talks_about_allergens(sentence: str, avoided: set[str]) -> bool:
    """Whether the sentence claims something about an allergen, outside of a dish's name."""
    rest = sentence.lower()
    for name in ALL_DISH_NAMES:
        rest = rest.replace(name, " ")
    risky_words = [ALLERGEN_TALK, *(AVOIDED_TALK[name] for name in avoided & AVOIDED_TALK.keys())]
    return any(words.search(rest) for words in risky_words)


def keep_checked_sentences(
    text: str | None, allowed_names: list[str], allow_questions: bool = False, avoided: set[str] | None = None
) -> str | None:
    """Keep the sentences that pass every check. None means nothing was left."""
    sentences = re.split(r"(?<=[.!?])\s+", re.sub(r"\s*[—–]\s*|\s+-\s+", ", ", text or "").strip())
    kept = [
        sentence
        for sentence in sentences
        if sentence
        and not ONLY_CODE_MAY_SAY.search(sentence)
        and not names_missing_dish(sentence, allowed_names)
        and not talks_about_allergens(sentence, avoided or set())
        and (allow_questions or not sentence.endswith("?"))
    ]
    return " ".join(kept) or None
