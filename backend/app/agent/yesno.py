"""Decides whether a message is a clear yes or a clear no. No model is involved."""

import re
from typing import Literal

YES_PHRASES = {
    "yes", "y", "yeah", "yep", "yup", "ok", "okay", "sure", "confirm", "confirmed", "yes please", "yes confirm",
    "yes place it", "yes place the order", "yes go ahead", "place it", "place order", "place the order", "go ahead",
    "do it", "sounds good", "order it", "please place it", "ok place it", "yes order it", "please order it", "go for it", "haan", "ji", "haan ji", "ji haan", "theek hai",
    "sahi hai", "kar do", "haan kar do", "order kar do", "haan order kar do", "yes kar do",
    "kar dijiye", "haan kar dijiye", "haan ji kar do", "ji haan kar do", "haan theek hai", "place kar do", "haan place kar do", "bilkul", "haan bilkul", "हाँ", "हां", "जी", "ठीक है",
    "कर दो", "हाँ कर दो", "हां कर दो",
}  # fmt: skip
# Spoken Hindi reaches us in English letters, and the same word is spelled in several ways.
SAME_WORDS = {"haa": "haan", "han": "haan", "ha": "haan", "haanji": "haan ji", "kardo": "kar do", "krdo": "kar do", "thik": "theek"}
# "Place it if it's taking orders" is a full yes, because placing always checks that first.
ALREADY_CHECKED = re.compile(r" if (?:its|it is|they are|theyre|the restaurant is) (?:still )?(?:taking|accepting) orders(?: now)?$")
NO_PHRASES = {
    "no", "n", "nope", "nah", "no thanks", "no thank you", "stop", "cancel", "dont", "do not", "not now", "nahi",
    "nahin", "nai", "mat karo", "nahi mat karo", "ruko", "rehne do", "nahi rehne do", "nahi chahiye", "नहीं", "मत करो", "रुको",
}  # fmt: skip


def read_yes_or_no(message: str) -> Literal["yes", "no"] | None:
    """Return yes or no only if the whole message says so.

    "Yes but make it two" is not a yes. Placing the old order then would be wrong.
    """
    # Hindi vowel signs are not letters to a regular expression, so only punctuation is removed.
    text = re.sub(r"['’]", "", message.lower())
    words = [SAME_WORDS.get(word, word) for word in re.split(r"[\s.,!?;:।👍🙏-]+", text) if word]
    # "Yes yes!" means the same as "yes".
    phrase = " ".join(word for index, word in enumerate(words) if index == 0 or word != words[index - 1])
    phrase = ALREADY_CHECKED.sub("", phrase)
    # "Yes, do it" is two yeses in a row, so either half may be any of the phrases.
    first, _, rest = phrase.partition(" ")
    if phrase in YES_PHRASES or (first in YES_PHRASES and rest in YES_PHRASES):
        return "yes"
    if phrase in NO_PHRASES:
        return "no"
    return None
