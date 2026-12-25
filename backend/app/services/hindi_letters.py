"""Writes Hindi in English letters, such as "मुझे डोसा चाहिए" as "mujhe dosa chahiye".

Google hears Hindi best and writes it in Hindi letters. The menu, the budget and the allergy rules read English letters.
"""

import re
import unicodedata
from difflib import get_close_matches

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

# English words that people use in Hindi, and Hindi words with a usual spelling.
COMMON_WORDS = {
    "ऑर्डर": "order", "आर्डर": "order", "ओर्डर": "order", "ओडर": "order", "प्लेस": "place", "प्लीज": "please", "प्लीज़": "please",
    "अंडर": "under", "ऐड": "add", "एड": "add", "कार्ट": "cart", "काट": "cart", "लाइट": "light", "हेल्दी": "healthy",
    "स्पाइसी": "spicy", "स्वीट": "sweet", "डेजर्ट": "dessert", "डिजर्ट": "dessert", "ड्रिंक": "drink", "रेस्टोरेंट": "restaurant",
    "रेस्टोरेंट्स": "restaurants", "रेस्टॉरेंट": "restaurant", "डिनर": "dinner", "लंच": "lunch", "ब्रेकफास्ट": "breakfast",
    "एलर्जी": "allergy", "एलर्जिक": "allergic", "पीनट": "peanut", "मिल्क": "milk", "डेयरी": "dairy", "ग्लूटेन": "gluten",
    "विदाउट": "without", "विथ": "with", "नो": "no", "नॉट": "not", "यस": "yes", "ओके": "ok", "कन्फर्म": "confirm",
    "कैंसिल": "cancel", "कैंसल": "cancel", "ट्रैक": "track", "रिमूव": "remove", "चेंज": "change", "क्लियर": "clear", "टोटल": "total",
    "प्लेट": "plate", "मिनट": "minutes", "मिनिट": "minutes", "रुपये": "rupees", "रुपए": "rupees", "रुपे": "rupees", "रुपीज": "rupees",
    "बजट": "budget", "चीप": "cheap", "सजेस्ट": "suggest", "शो": "show", "थैंक": "thank", "थैंक्यू": "thank you", "यू": "you",
    "जैन": "jain", "वेजिटेरियन": "vegetarian", "नॉनवेज": "nonveg", "नॉन": "non", "क्या": "kya", "में": "mein", "मैं": "main",
    "चाहिए": "chahiye", "चाहिये": "chahiye", "हाँ": "haan", "हां": "haan", "हाँजी": "haan ji", "हांजी": "haan ji", "ठीक": "theek",
    "धन्यवाद": "dhanyavaad", "शुक्रिया": "shukriya", "सस्ता": "sasta", "मूंगफली": "moongfali", "मूँगफली": "moongfali",
    "दूध": "doodh", "अंडा": "anda", "अंडे": "ande", "गेहूं": "gehun", "पांच": "paanch", "पाँच": "paanch", "तीन": "teen", "चार": "char",
    "नहीं": "nahi", "रहने": "rehne", "कुछ": "kuch", "मैंने": "maine", "अच्छा": "accha", "अच्छी": "acchi", "वाला": "wala", "वाली": "wali",
    "साथ": "saath", "दाम": "daam", "काम": "kaam", "नान": "naan", "टाइम": "time", "पहले": "pehle", "बिल्कुल": "bilkul", "ज्यादा": "zyada",
    "मंगवा": "mangwa", "मँगवा": "mangwa", "मंगा": "manga",
}  # fmt: skip
CONSONANTS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "n", "ट": "t", "ठ": "th",
    "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n", "प": "p", "फ": "ph", "ब": "b", "भ": "bh",
    "म": "m", "य": "y", "र": "r", "ल": "l", "ळ": "l", "व": "v", "श": "sh", "ष": "sh", "स": "s", "ह": "h",
}  # fmt: skip
VOWELS = {
    "अ": "a", "आ": "aa", "इ": "i", "ई": "i", "उ": "u", "ऊ": "oo", "ऋ": "ri", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "o",
    "ा": "a", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ॉ": "o", "ॅ": "e",
}  # fmt: skip
NASALS = {"ं", "ँ"}
NO_VOWEL = "्"
DOT = "़"
HINDI_WORD = re.compile(r"[\u0900-\u0963]+")
# After one of these, or a verb ending in "a" or "ne" such as "mangwa" and "rahne", "do" means "please do". Anywhere else it is the number two.
VERBS_BEFORE_DO = {"kar", "de", "bhej", "rakh", "bol", "la"}
COUNTED_NEXT = re.compile(r"\s*(?:प्लेट|पीस|पैकेट|plate|piece|packet)")


# Everyday Hindi words that no English sentence has. "Do" and "me" are left out, because they are also English.
HINDI_IN_ENGLISH_LETTERS = set(
    "hai hain mujhe mera meri maine kuch kuchh kya kar karo karna karni ka ki ke ko se mein nahi nahin haan aur bhai chahiye chahie "
    "ek theek accha bola wala andar dena mangwa bhi uske iske abhi mat".split()
)


def is_hindi_in_english_letters(text: str) -> bool:
    """Whether a sentence such as "maine bola na, order place kar do" is Hindi. One word alone could be a name."""
    return len(HINDI_IN_ENGLISH_LETTERS & set(re.findall(r"[a-z]+", text.lower()))) >= 2


def has_hindi_letters(text: str) -> bool:
    """Whether any word is in Hindi letters."""
    return bool(HINDI_WORD.search(text))


def write_in_english_letters(text: str) -> str:
    """Write every Hindi word in English letters, and food words the way the menu does. English words stay as they are."""
    known = {unicodedata.normalize("NFC", hindi): english for hindi, english in (HINDI_FOOD_WORDS | COMMON_WORDS).items()}
    food = [unicodedata.normalize("NFC", word) for word in HINDI_FOOD_WORDS if len(word) >= 5]
    written: list[str] = []

    def replace(match: re.Match[str]) -> str:
        word = match.group()
        before = written[-1] if written else ""
        # A long food word may be slightly misheard, such as "मसाल". A short one must be exact, or "karni" would become "curry".
        close = get_close_matches(word, food, n=1, cutoff=0.75) if len(word) >= 4 and word not in known else []
        if word == "दो":
            is_verb = before in VERBS_BEFORE_DO or before.endswith(("a", "ne"))
            # "Ek gulab jamun do" ends with "give me", but "haan do" could mean two.
            is_give = len(written) >= 2 and not match.string[match.end() :].strip(" .।!")
            is_counted = COUNTED_NEXT.match(match.string, match.end())
            english = "do" if (is_verb or is_give) and not is_counted else "2"
        else:
            english = known.get(word) or (known[close[0]] if close else spell(word))
        written.append(english)
        return english

    # "Mysore masala dosa" is often heard as "masoor", which is a lentil.
    text = re.sub(r"\b(?:masoor|maisoor|mysoor|maisur|mysuru)(?= masala)", "mysore", text, flags=re.IGNORECASE)
    return HINDI_WORD.sub(replace, unicodedata.normalize("NFC", text)).replace("।", ".")


def spell(word: str) -> str:
    """Spell one word letter by letter. A Hindi consonant carries a silent-looking "a", which speech often drops."""
    sounds: list[list[str]] = []  # Pairs of a consonant and its vowel. "?" is the "a" that may be dropped.
    for letter in word:
        if letter in CONSONANTS:
            sounds.append([CONSONANTS[letter], "?"])
        elif letter in NASALS and sounds:
            sounds[-1][1] = sounds[-1][1].replace("?", "a") + "n"
        elif letter == NO_VOWEL and sounds:
            sounds[-1][1] = ""
        elif letter == DOT and sounds:
            sounds[-1][0] = {"j": "z", "ph": "f"}.get(sounds[-1][0], sounds[-1][0])
        elif letter in VOWELS:
            is_sign = sounds and sounds[-1][1] == "?" and letter not in "अआइईउऊऋएऐओऔऑ"
            if is_sign:
                sounds[-1][1] = VOWELS[letter]
            else:
                sounds.append(["", VOWELS[letter]])
    for place in range(len(sounds) - 1, -1, -1):
        if sounds[place][1] != "?":
            continue
        is_last = place == len(sounds) - 1
        # "Kitana" is said "kitna": the "a" goes between two full sounds.
        is_between = 0 < place < len(sounds) - 1 and sounds[place - 1][1] != "" and sounds[place + 1][1] != ""
        sounds[place][1] = "" if (is_last and place > 0) or is_between else "a"
    if sounds:
        # "Bhi" and "aloo" are written short at the end.
        sounds[-1][1] = re.sub(r"^ee(?=n?$)", "i", sounds[-1][1])
    return "".join(consonant + vowel for consonant, vowel in sounds)
