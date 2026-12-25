"""Decides whether a message is a clear yes, a clear no, or a goodbye. No model is involved."""

import re
import unicodedata
from typing import Literal

# Weak agreement. With a "thank you" it means goodbye, not yes.
OKAY = r"ok|okay|alright|all right|fine|thats fine|theek hai"
# "Kar do" is "do it". "दो" stays in Hindi letters, because it also means two and must not look like the English "do".
KAR_DO = r"(?:kar|mangwa) (?:do|दो|dijiye|dena|lo|lijiye)"
AGREE = (
    OKAY + r"|yes|y|yeah|yea|ya|yep|yup|sure|of course|absolutely|definitely|confirm|confirmed|done|go ahead|go for it"
    r"|(?:confirm|place|order|get|book|do) (?:it|this|that|(?:the |my |this |that )?order)|works for me|that works"
    r"|(?:sounds|looks) (?:good|great|perfect)|haan|ji|bilkul|sahi hai"
    r"|(?:order |place |confirm )*" + KAR_DO
)
# Words that may stand around a yes without changing it. Alone they mean nothing.
AROUND = r"please|now|then|just|so|and|well|great|good|perfect|nice|cool|genie|you can|can you|could you|lets|for me|thanks|thank you|bhai|yaar|na"
# "हाँ, order कर दो" can reach us as "Yes, order." Only after the yes, because "order done?" is a question.
AFTER_YES = r"order|the order|be order|please do"
CLEAR_YES = re.compile(rf"(?:(?:{AROUND}) )*(?:{AGREE})(?: (?:{AGREE}|{AROUND}|{AFTER_YES}))*")
# What speech to text makes of "place it" and "yes". They mean nothing else while an order waits for its yes.
MISHEARD_PLACE_IT = re.compile(r"\b(?:please|plays?|played|placed|pleased|plate|palace|police|place) ?(?:it|its|set|sit|sat|eat|at)\b")
MISHEARD_YES = re.compile(r"^(?:es|yas|yess|yesh|s|yet)\b")
LONGEST_SHORT_ANSWER = 6
# "Place it if it's taking orders" is a full yes, because placing always checks that first.
ALREADY_CHECKED = re.compile(r" if (?:its|it is|they are|theyre|the restaurant is) (?:still )?(?:taking|accepting) orders(?: now)?$")

# "I told you already, place the order": a clear command with other words around it.
ORDER_COMMAND = re.compile(rf"\b(?:place (?:it|this|that|(?:the |my )?order)|order it|confirm|(?:place|order) {KAR_DO}|{KAR_DO} (?:place|order))(?= |$)")
# With any of these, the command may be off, for later, or for something else.
MAKES_IT_UNCLEAR = re.compile(
    r"\b(?:no|not|dont|never|nahi|mat|but|lekin|par|magar|if|agar|when|after|before|first|pehle|later|baad|tomorrow|kal|wait|ruko|instead"
    r"|and|aur|also|bhi|change|remove|cancel|how|what|which|why|will|did|kya|kyu|kyun|kaise|kitna|kitne|from|one|two|three|four|five|teen|char)\b"
    r"|\d|पहले|बाद|अगर|क्या|क्यों|कैसे|कितन|कल|भी|हटा"
)

GOODBYE = r"thanks|thank you|bye|goodbye|good night|shukriya|dhanyavaad|dhanyawad|धन्यवाद|शुक्रिया"
AROUND_GOODBYE = rf"{OKAY}|so much|very much|a lot|genie|thats all|thats it|great|good|perfect|nice|cool|bas|and|for now"
CLEAR_GOODBYE = re.compile(rf"(?:(?:{AROUND_GOODBYE}) )*(?:{GOODBYE})(?: (?:{GOODBYE}|{AROUND_GOODBYE}))*")

NO_PHRASES = {
    "no", "n", "nope", "nah", "no thanks", "no thank you", "stop", "cancel", "dont", "do not", "not now", "nahi",
    "nai", "mat karo", "nahi mat karo", "abhi mat karo", "order mat karo", "abhi nahi", "ruko", "rehne do", "nahi rehne do",
    "rehne दो", "nahi rehne दो", "nahi chahiye",
}  # fmt: skip
# Speech to text spells one Hindi word in many ways, in both kinds of letters. "Anji" is what it made of "haanji".
SAME_WORDS = {
    "haa": "haan", "han": "haan", "ha": "haan", "haanji": "haan ji", "hanji": "haan ji", "anji": "haan ji", "kardo": "kar do",
    "krdo": "kar do", "kardu": "kar do", "karada": "kar do", "mangwado": "mangwa do", "thik": "theek", "teeke": "theek hai",
    "nahin": "nahi", "nihin": "nahi",
    "हाँ": "haan", "हां": "haan", "हा": "haan", "हाँजी": "haan ji", "हांजी": "haan ji", "जी": "ji", "यस": "yes", "ओके": "ok",
    "कर": "kar", "लो": "lo", "लीजिए": "lijiye", "लीजिये": "lijiye", "मैंने": "maine", "बोला": "bola", "करदो": "kar do", "दीजिए": "dijiye", "दीजिये": "dijiye", "देना": "dena", "मंगवा": "mangwa", "मँगवा": "mangwa",
    "प्लेस": "place", "प्लीज": "please", "प्लीज़": "please", "कन्फर्म": "confirm", "ऑर्डर": "order", "आर्डर": "order", "ओर्डर": "order",
    "ओडर": "order", "ओड़र": "order", "ऑडर": "order", "ठीक": "theek", "है": "hai", "सही": "sahi", "बिल्कुल": "bilkul",
    "भाई": "bhai", "यार": "yaar", "ना": "na", "नहीं": "nahi", "मत": "mat", "करो": "karo", "अभी": "abhi", "रहने": "rehne",
    "रुको": "ruko", "चाहिए": "chahiye", "लेकिन": "lekin", "पर": "par", "मगर": "magar", "और": "aur",
}  # fmt: skip
# A "yes" with one of these beside it asks for something else.
CHANGES_THE_YES = {"nahi", "mat", "lekin", "par", "magar", "aur"}
# "Do" may not be shortened, because "kar do do" can mean "make it two".
NEVER_SHORTENED = {"do", "दो"}


def simplify(message: str) -> str:
    """Lower case, no punctuation, one spelling per word, and "yes yes" as one yes."""
    # Hindi vowel signs are not letters to a regular expression, so only punctuation is removed.
    # NFC gives letters with a dot, such as "ड़", one spelling.
    text = re.sub(r"['’]", "", unicodedata.normalize("NFC", message.lower()))
    words = [SAME_WORDS.get(word, word) for word in re.split(r"[\s.,!?;:।👍🙏-]+", text) if word]
    return " ".join(word for index, word in enumerate(words) if index == 0 or word != words[index - 1] or word in NEVER_SHORTENED)


def read_yes_or_no(message: str, is_order_waiting: bool = False) -> Literal["yes", "no"] | None:
    """Return yes or no only if the whole message says so. While an order waits, a misheard "place it" counts too.

    "Yes but make it two" is not a yes. Placing the old order then would be wrong.
    """
    phrase = ALREADY_CHECKED.sub("", simplify(message))
    if is_order_waiting:
        phrase = MISHEARD_YES.sub("yes", MISHEARD_PLACE_IT.sub("place it", phrase))
    if is_goodbye(message):
        return None
    if CLEAR_YES.fullmatch(phrase):
        return "yes"
    if phrase in NO_PHRASES:
        return "no"
    return None


def is_order_command(message: str) -> bool:
    """True for "arre maine bola na, place kar do", and for a short answer with nothing in it that changes the order.

    It only counts if the model also reads the message as "place it".
    """
    phrase = simplify(message)
    if "?" in message or MAKES_IT_UNCLEAR.search(phrase):
        return False
    return bool(ORDER_COMMAND.search(phrase)) or len(phrase.split()) <= LONGEST_SHORT_ANSWER


def is_goodbye(message: str) -> bool:
    """True for "okay, thank you". "Yes, thank you" is a yes, and "no, thank you" is a no."""
    return bool(CLEAR_GOODBYE.fullmatch(simplify(message)))


def choose_words_to_read(text: str, original: str | None) -> str:
    """Speech is heard twice, in English letters and in the user's own language. Return the one Genie should read.

    English letters are the default, because the food search reads them. But "haanji, kar do" arrived there as "Anji,
    karada", so a clear answer in the user's own words wins. It also wins if it takes back an English yes.
    """
    if original is None:
        return text
    is_clear = read_yes_or_no(original) is not None or is_goodbye(original)
    is_changed = read_yes_or_no(text) == "yes" and CHANGES_THE_YES & set(simplify(original).split())
    return original if is_clear or is_changed else text
