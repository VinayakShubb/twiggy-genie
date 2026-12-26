"""Things people ask for that Twiggy can't do. Code answers them, because a model might promise them."""

import re

ALLOWED_AMOUNTS_NOTE = "You can order 1 to 20 of a dish. How many would you like?"

# "Order 0 dosas" or "order -2 dosas".
IMPOSSIBLE_AMOUNT = re.compile(r"(?:^|\s)(?:-\s?\d+|0)\s+[a-z]")
CUSTOM_COOKING = re.compile(
    r"\b(?:(?:extra|less|more|no|without)\s+(?:cheese|salt|oil|butter|sugar|ghee|sauce|chutney|masala|gravy|ice))\b"
)
HEALTH = re.compile(
    r"\b(?:diabet\w*|sugar patient|pregnan\w*|blood pressure|cholesterol|kidney|heart (?:patient|problem|disease|condition))\b"
)
PROFILE_CHANGE = re.compile(
    r"\b(?:change|update|set|switch)\b.{0,25}\b(?:address|location|city|diet)\b"
    r"|\bdeliver (?:it |this |the order )?to\b|\b(?:send|bring|ship|place|order) (?:it|this|that|(?:the |my )?order) "
    r"(?:to|at(?! once\b| \d{1,2} ?(?:am|pm)?\b))\b"
)
MONEY = re.compile(r"\b(?:coupons?|discounts?|promo\w*|cash|cod|upi|(?:credit|debit) card|pay|payments?|refunds?)\b")

MONEY_NOTE = (
    "I can't take payments, apply coupons or give refunds here. The total I show is the full price, "
    "and you can cancel an order until the kitchen starts cooking."
)


def list_limits(message: str) -> list[str]:
    """Say honestly what can't be done, for a message that also asks for food."""
    text = message.lower()
    notes = []
    if PROFILE_CHANGE.search(text):
        notes.append("I can't change your address or diet in the chat. You can do that in your profile.")
    if custom := CUSTOM_COOKING.search(text):
        notes.append(f"I can't pass on cooking requests such as \"{custom.group()}\", so dishes come as the restaurant makes them.")
    if HEALTH.search(text):
        notes.append("I can't give medical advice, so please check with your doctor what suits you.")
    return notes
