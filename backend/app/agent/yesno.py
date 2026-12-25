"""Decides whether a message is a clear yes, a clear no, or a goodbye. No model is involved."""

import re
from typing import Literal

# Weak agreement. With a "thank you" it means goodbye, not yes.
OKAY = r"ok|okay|alright|all right|fine|thats fine|theek hai|ठीक है"
AGREE = (
    OKAY + r"|yes|y|yeah|yea|ya|yep|yup|sure|of course|absolutely|definitely|confirm|confirmed|done|go ahead|go for it"
    r"|(?:confirm|place|order|get|book|do) (?:it|this|that|(?:the |my |this |that )?order)|works for me|that works"
    r"|(?:sounds|looks) (?:good|great|perfect)|haan|ji|bilkul|sahi hai|(?:order |place )?kar (?:do|dijiye|dena)"
    r"|हाँ|हां|जी|कर दो|कर दीजिए"
)
# Words that may stand around a yes without changing it. Alone they mean nothing.
AROUND = r"please|now|then|just|so|and|well|great|good|perfect|nice|cool|genie|you can|can you|could you|lets|for me|thanks|thank you"
# "हाँ, order कर दो" can reach us as "Yes, order." Only after the yes, because "order done?" is a question.
AFTER_YES = r"order|the order|ऑर्डर|ऑर्डर कर दो"
CLEAR_YES = re.compile(rf"(?:(?:{AROUND}) )*(?:{AGREE})(?: (?:{AGREE}|{AROUND}|{AFTER_YES}))*")
# "Place it if it's taking orders" is a full yes, because placing always checks that first.
ALREADY_CHECKED = re.compile(r" if (?:its|it is|they are|theyre|the restaurant is) (?:still )?(?:taking|accepting) orders(?: now)?$")

GOODBYE = r"thanks|thank you|bye|goodbye|good night|shukriya|dhanyavaad|dhanyawad|धन्यवाद|शुक्रिया"
AROUND_GOODBYE = rf"{OKAY}|so much|very much|a lot|genie|thats all|thats it|great|good|perfect|nice|cool|bas|and|for now"
CLEAR_GOODBYE = re.compile(rf"(?:(?:{AROUND_GOODBYE}) )*(?:{GOODBYE})(?: (?:{GOODBYE}|{AROUND_GOODBYE}))*")

NO_PHRASES = {
    "no", "n", "nope", "nah", "no thanks", "no thank you", "stop", "cancel", "dont", "do not", "not now", "nahi",
    "nahin", "nai", "mat karo", "nahi mat karo", "ruko", "rehne do", "nahi rehne do", "nahi chahiye", "नहीं", "मत करो", "रुको",
}  # fmt: skip
# Spoken Hindi reaches us in English letters, and the same word is spelled in several ways.
SAME_WORDS = {"haa": "haan", "han": "haan", "ha": "haan", "haanji": "haan ji", "kardo": "kar do", "krdo": "kar do", "thik": "theek"}


def simplify(message: str) -> str:
    """Lower case, no punctuation, one spelling per word, and "yes yes" as one yes."""
    # Hindi vowel signs are not letters to a regular expression, so only punctuation is removed.
    text = re.sub(r"['’]", "", message.lower())
    words = [SAME_WORDS.get(word, word) for word in re.split(r"[\s.,!?;:।👍🙏-]+", text) if word]
    return " ".join(word for index, word in enumerate(words) if index == 0 or word != words[index - 1])


def read_yes_or_no(message: str) -> Literal["yes", "no"] | None:
    """Return yes or no only if the whole message says so.

    "Yes but make it two" is not a yes. Placing the old order then would be wrong.
    """
    phrase = ALREADY_CHECKED.sub("", simplify(message))
    if is_goodbye(message):
        return None
    if CLEAR_YES.fullmatch(phrase):
        return "yes"
    if phrase in NO_PHRASES:
        return "no"
    return None


def is_goodbye(message: str) -> bool:
    """True for "okay, thank you". "Yes, thank you" is a yes, and "no, thank you" is a no."""
    return bool(CLEAR_GOODBYE.fullmatch(simplify(message)))
