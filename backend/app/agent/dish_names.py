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


def find_wanted_dish_names(text: str) -> list[str]:
    """The dishes named in the text, without the ones turned down: "pani puri, not masala dosa" is only pani puri."""
    text = text.lower()
    wanted = []
    for name in find_dish_names(text):
        turned_down = rf"\b(?:not|no|instead of|don'?t want)\s+(?:the\s+|a\s+)?{name}|{name}\s+(?:nahi|mat\b|नहीं|मत)"
        if not re.search(turned_down, text):
            wanted.append(name)
    return wanted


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
