"""The names of all dishes Twiggy sells, and ways to find them in a message."""

import re
import unicodedata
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


# How speech to text writes these words in Hindi letters.
HINDI_FOOD_WORDS = {
    "मसाला": "masala", "डोसा": "dosa", "दोसा": "dosa", "मैसूर": "mysore", "इडली": "idli", "सांभर": "sambar", "सांबर": "sambar",
    "मेदु": "medu", "मेदू": "medu", "वड़ा": "vada", "वडा": "vada", "पाव": "pav", "भाजी": "bhaji", "पानी": "pani", "पूरी": "puri",
    "पुरी": "puri", "भेल": "bhel", "दाबेली": "dabeli", "डाबेली": "dabeli", "रसमलाई": "rasmalai", "गुलाब": "gulab",
    "जामुन": "jamun", "फ्रूट": "fruit", "कस्टर्ड": "custard", "चॉकलेट": "chocolate", "ब्राउनी": "brownie", "आलू": "aloo",
    "पराठा": "paratha", "बटर": "butter", "चिकन": "chicken", "पनीर": "paneer", "टिक्का": "tikka", "सलाद": "salad",
    "चिली": "chilli", "छोले": "chole", "भटूरे": "bhature", "दाल": "dal", "मखनी": "makhani", "एग": "egg", "बिरयानी": "biryani",
    "बिरियानी": "biryani", "फ्राइड": "fried", "राइस": "rice", "फिश": "fish", "फ्राई": "fry", "करी": "curry", "प्रॉन": "prawn",
    "मटन": "mutton", "जीरा": "jeera", "लेमन": "lemon", "कढ़ाई": "kadai", "कड़ाई": "kadai", "खिचड़ी": "khichdi",
    "हैदराबादी": "hyderabadi", "रवा": "rava", "उपमा": "upma", "शेजवान": "schezwan", "चाट": "chaat", "वेज": "veg", "दम": "dum",
    "हक्का": "hakka", "नूडल्स": "noodles", "मंचूरियन": "manchurian", "थाली": "thali", "चिक्की": "chikki", "काठी": "kathi",
    "रोल": "roll", "स्पेशल": "special", "लार्ज": "large", "रेगुलर": "regular", "कॉम्बो": "combo", "तीखा": "spicy", "मीठा": "sweet",
}  # fmt: skip


def write_food_in_english(text: str) -> str:
    """Turn "पानी पूरी चाहिए" into "pani puri चाहिए", because the menu and all rules use English letters."""
    known = {unicodedata.normalize("NFC", hindi): english for hindi, english in HINDI_FOOD_WORDS.items()}

    def replace(match: re.Match[str]) -> str:
        word = match.group()
        # A long word may be slightly misheard, such as "मसाल". A short one must be exact.
        close = get_close_matches(word, known, n=1, cutoff=0.75 if len(word) >= 4 else 1.0)
        return known[close[0]] if close else word

    # "Mysore masala dosa" is often heard as "masoor", which is a lentil.
    text = re.sub(r"\b(?:masoor|maisoor|mysoor|maisur|mysuru)(?= masala)", "mysore", text, flags=re.IGNORECASE)
    return re.sub(r"[\u0900-\u0963]+", replace, unicodedata.normalize("NFC", text))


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
