"""The names of all dishes Twiggy sells, and ways to find them in a message."""

import re
from difflib import get_close_matches

DISH_NAMES = (
    "Aloo Paratha, Bhel Puri, Butter Chicken, Chettinad Chicken, Chicken Kathi Roll, Chilli Paneer, Chocolate Brownie, "
    "Chole Bhature, Crab Masala, Dabeli, Dal Makhani, Egg Biryani, Egg Fried Rice, Fish Fry, Fruit Custard, "
    "Grilled Chicken Bowl, Gulab Jamun, Hyderabadi Chicken Biryani, Idli Sambar, Jeera Rice, Kadai Paneer, "
    "Kung Pao Chicken, Lemon Rice, Masala Dosa, Medu Vada, Millet Khichdi, Mutton Biryani, Mysore Masala Dosa, "
    "Paneer Biryani, Paneer Butter Masala, Paneer Tikka Salad, Pani Puri, Pav Bhaji, Peanut Chikki, Prawn Curry, "
    "Quinoa Salad, Rasmalai, Rava Upma, Rogan Josh, Schezwan Fried Rice, Sprouts Chaat, Vada Pav, Veg Dum Biryani, "
    "Veg Hakka Noodles, Veg Manchurian, Veg Thali"
)


# In these patterns every dish name has already become a mark such as "<0>".
DISH_LIST = r"<\d+>(?:(?:\s*,\s*|\s+)(?:(?:and|or|nor|aur|ya|also|too|bhi|the|a)\s+)*<\d+>)*"
REFUSED_BEFORE = re.compile(
    r"(?<!why )\b(?:not|no|never|without|except|instead of|other than|hate|avoid"
    r"|(?:don'?t|do not|didn'?t|did not) (?:really )?(?:want|like|need|add|order|give me|show me|suggest)(?: to (?:have|eat|order))?)\s+"
    rf"(?:(?:the|a|an|any|some|this|that|more|to|have|eat)\s+)*({DISH_LIST})"
)
REFUSED_AFTER = re.compile(rf"({DISH_LIST})\s+(?:(?:bhi|to|ko|bilkul)\s+)?(?:nahi|nahin|nai|mat|नहीं|मत)")


def find_refused_dish_names(text: str) -> list[str]:
    """The dishes turned down: both in "I don't want gulab jamun and rasmalai", and in "dosa nahi chahiye"."""
    names = find_dish_names(text)
    marked = text.lower().replace("’", "'")
    for number, name in sorted(enumerate(names), key=lambda pair: -len(pair[1])):
        marked = marked.replace(name, f"<{number}>")
    lists = [*REFUSED_BEFORE.findall(marked), *REFUSED_AFTER.findall(marked)]
    refused = {int(number) for found in lists for number in re.findall(r"<(\d+)>", found)}
    return [name for number, name in enumerate(names) if number in refused]


def find_wanted_dish_names(text: str) -> list[str]:
    """The dishes named in the text, without the ones turned down: "pani puri, not masala dosa" is only pani puri."""
    refused = find_refused_dish_names(text)
    return [name for name in find_dish_names(text) if name not in refused]


def update_refused_dishes(refused: list[str], message: str) -> list[str]:
    """Remember what the user turned down in this chat, until they ask for it again. Names are spelled as on the menu."""
    names = ({name.lower() for name in refused} | set(find_refused_dish_names(message))) - set(find_wanted_dish_names(message))
    return [name for name in DISH_NAMES.split(", ") if name.lower() in names]


def find_dish_names(text: str) -> list[str]:
    """Every dish named in the text, in the order they appear."""
    text = text.lower()
    found: dict[int, str] = {}
    # The longest name goes first, so "mysore masala dosa" is not also "masala dosa".
    for name in sorted(DISH_NAMES.lower().split(", "), key=len, reverse=True):
        position = text.find(name)
        if position >= 0:
            found[position] = name
            text = text.replace(name, "#" * len(name))
    return [found[position] for position in sorted(found)]


def fix_spelling(name: str) -> str:
    """Turn "medu wada" into "medu vada". Only the misspelled word changes, and only if that gives a real dish.

    A correct food word never changes. Otherwise "veg biryani" would become "egg biryani".
    """
    food_words = set(re.findall(r"[a-z]+", DISH_NAMES.lower()))
    joined = {dish.replace(" ", ""): dish for dish in DISH_NAMES.lower().split(", ")}
    if name.lower().strip() in joined:
        return joined[name.lower().strip()]
    fixed = []
    for word in name.lower().split():
        close = [] if word in food_words else get_close_matches(word, food_words, n=1, cutoff=0.7)
        fixed.append(close[0] if close else word)
    return " ".join(fixed) if find_dish_names(" ".join(fixed)) else name


def keep_dish_only(text: str) -> str:
    """Turn "add more pav bhaji large" into "pav bhaji large". A wish keeps its words: "some dessert" is "dessert"."""
    text = re.sub(r"^\s*(?:a|an|any|some)\s+", "", fix_spelling(text))
    names = find_dish_names(text)
    versions = re.findall(r"\b(?:regular|large|combo|special)\b", text.lower())
    return " ".join([names[0], *versions]) if names else text
