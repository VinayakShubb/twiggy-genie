"""Genie's fixed Hindi sentences. Anything about money or an order is written here by hand, so no model words it.

Hindi is in Devanagari and English words in English letters, because the voice then pronounces both correctly.
"""

import re
from typing import Any

STATUS_SENTENCES = {
    "PLACED": "आपका order हो गया! {restaurant} जल्दी ही उसे accept करेगा।",
    "ACCEPTED": "{restaurant} ने आपका order accept कर लिया है।",
    "PREPARING": "{restaurant} आपका खाना बना रहा है।",
    "OUT_FOR_DELIVERY": "आपका खाना रास्ते में है।",
    "DELIVERED": "आपका order पहुँच गया। मज़े से खाइए!",
    "CANCELLED": "आपका order cancel हो गया है।",
}

LOOK_AT_SCREEN = "मैंने जवाब screen पर लिख दिया है, एक बार देख लीजिए।"

# The English sentence from the chat, and what she says instead. A group in brackets is a value to copy.
FIXED_SENTENCES = [
    (r"That's ₹(\d+), which is a large order\..*", "ये {0} rupees का बड़ा order है। पक्का कर दूँ? एक बार फिर हाँ बोल दीजिए।"),
    (r"No problem, I haven't placed anything\..*", "कोई बात नहीं, मैंने order नहीं किया। कुछ हल्का, ज़्यादा spicy या सस्ता चाहिए, या कुछ और ही?"),
    (r"There is no order yet\..*", "अभी कोई order नहीं है। क्या खाने का मन है?"),
    (r"Which one would you like\? You can say.*", "कौन सा चाहिए? नाम या number बोल दीजिए।"),
    (r"Let me say the total once more first\.", "एक बार total फिर से सुन लीजिए।"),
    (r"Say yes or place it, and I'll order this\.", "बस हाँ या place it बोल दीजिए, मैं order कर दूँगी।"),
    (r"You're welcome! See you soon\.", "आपका स्वागत है! फिर मिलते हैं।"),
    (r"You're welcome! I haven't placed.*", "आपका स्वागत है! Order अभी नहीं किया है, वो आपके cart में है। फिर मिलते हैं।"),
    (r"That order is already placed\..*", "ये order तो पहले ही हो चुका है।"),
    (r"Not yet, because I haven't placed it\..*", "अभी order नहीं किया है। आपके हाँ बोलते ही restaurant को चला जाएगा।"),
    (r"Done, I've started a fresh cart for you\..*", "हो गया, आपका cart अब खाली है। क्या खाने का मन है?"),
    (r"That preview is out of date.*", "कुछ बदल गया है, तो एक बार फिर सुन लीजिए।"),
    (r"Great choice!", "बहुत बढ़िया!"),
    (r"These are good picks for you:", "ये आपको पसंद आएँगे।"),
    (r"Your cart is empty, so I'm not sure what to change\..*", "आपका cart खाली है। कौन सी dish चाहिए, और कितनी?"),
    (r"Happy to help! Are you in the mood for something spicy.*", "ज़रूर! कुछ spicy चाहिए, कुछ हल्का, या कुछ मीठा?"),
    (r"I can find food, fill your cart.*", "मैं खाना ढूँढ सकती हूँ, order कर सकती हूँ और उसे track कर सकती हूँ। क्या खाने का मन है?"),
    (r"You can order 1 to 20 of a dish\..*", "एक dish 1 से 20 तक order कर सकते हैं। कितनी चाहिए?"),
    (r"I can't take payments.*", "यहाँ payment, coupon या refund नहीं होता। जो total मैं बताती हूँ, वही पूरा दाम है।"),
    (r"Shall I empty your cart\?", "आपका cart खाली कर दूँ?"),
    (r"Your cart is empty\..*", "आपका cart खाली है। क्या खाने का मन है?"),
    (r"Shall I cancel your order from (.+) for ₹(\d+)\?", "{0} वाला {1} rupees का order cancel कर दूँ?"),
    (r"You have no order to cancel\.", "Cancel करने के लिए कोई order नहीं है।"),
]


def find_fixed_sentence(text: str) -> str | None:
    """The hand-written Hindi for a sentence the app itself wrote."""
    for english, hindi in FIXED_SENTENCES:
        if found := re.fullmatch(english, text):
            return hindi.format(*found.groups())
    return None


def describe_status(order: dict[str, Any]) -> str:
    """Where the order is, and how long it still takes."""
    sentence = STATUS_SENTENCES[order["status"]].format(restaurant=order["restaurant_name"])
    minutes = order.get("eta_remaining_minutes") or order.get("eta_minutes")
    is_coming = order["status"] not in {"DELIVERED", "CANCELLED"}
    return f"{sentence} करीब {minutes} minute में पहुँच जाएगा।" if minutes and is_coming else sentence


def describe_order(preview: dict[str, Any], items: str) -> str:
    """The total and the question. Warnings are written in English, so she points at them."""
    warning = "एक ज़रूरी बात screen पर लिखी है, उसे देख लीजिए। " if preview["warnings"] else ""
    return (
        f"{preview['restaurant_name']} से {items}। कुल {preview['total']} rupees, "
        f"करीब {preview['eta_minutes']} minute में आ जाएगा। {warning}Order कर दूँ?"
    )
