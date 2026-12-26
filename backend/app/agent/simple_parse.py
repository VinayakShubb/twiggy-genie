"""Fills the same form as the model, using plain rules.

It takes over when every model is busy or out of its free quota, so people can still order.
It also double-checks allergies, because missing one is dangerous.
"""

import re
from difflib import get_close_matches
from typing import Any

from app.agent.dish_names import find_dish_names, find_wanted_dish_names, fix_spelling, keep_dish_only
from app.agent.special_requests import MONEY, list_limits
from app.agent.state import Action, CartChange, Intent
from app.services.search_text import (
    ALLERGEN_WORDS,
    DELIVERY_TIME,
    NO_ONION_GARLIC,
    PRICE_LIMIT,
    PRICE_RANGE,
    find_price_range,
    get_words,
    split_query,
)

NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "ek": 1, "do": 2, "teen": 3, "char": 4, "paanch": 5,
}  # fmt: skip
NUMBER = rf"(\d+|{'|'.join(NUMBER_WORDS)})"

ALLERGIC_TO = re.compile(r"\ballerg(?:ic|y)\s+(?:to\s+)?((?:\w+(?:\s*,\s*|\s+and\s+|\s+or\s+)?){1,4})")
# "Moongfali se allergy hai", "doodh nahi chahiye" and "bina ande ke". The food comes before or after the warning.
HINDI_WARNING = re.compile(
    r"([^\s,.]+)\s+(?:(?:se|ki|ka|ke|से|की|का)\s+)?(?:allerg\w*|एलर्जी|nahi|nahin|mat|नहीं|मत)|(?:\bbina|बिना)\s+([^\s,.]+)"
)
HINDI_ALLERGENS = {
    "moongfali": "peanut", "mungfali": "peanut", "मूंगफली": "peanut", "मूँगफली": "peanut", "doodh": "dairy", "दूध": "dairy",
    "anda": "egg", "ande": "egg", "अंडा": "egg", "अंडे": "egg", "jhinga": "shellfish", "झींगा": "shellfish",
    "kaju": "tree_nut", "काजू": "tree_nut", "badam": "tree_nut", "बादाम": "tree_nut", "soya": "soy", "सोया": "soy",
    "gehun": "gluten", "गेहूं": "gluten",
}  # fmt: skip
WANTS_IT = re.compile(r"\b(?:with|want|craving|like|love|add|extra|more)\b")
# With any of these words the message may be a warning, so an allergen in it is never read as a wish.
MAY_BE_WARNING = re.compile(
    r"\b(?:no|not|never|without|free|allerg\w*|avoid|except|cant|cannot|dont|sick|hate|issues?|problems?|react\w*|intoleran\w*"
    r"|skip|remove|leave|nahi|nahin|mat|bina)\b"
)
# "Kar do" is "do it", and "do something" is English. Neither means two.
DO_IS_NOT_TWO = re.compile(
    r"\b((?:kar|de|bhej|mangwa|khila|dikha|bata|hata) )do\b|\bdo (?=something|anything|it\b|this\b|that\b|the\b|a\b|some\b|order\b|place\b|add\b)"
)
# "The pani puri for 92 rupees" says which one, and not how many.
MENTIONED_PRICE = re.compile(r"(?:₹|\brs\.?)\s*(\d+)|\b(\d+)\s*(?:₹|rs\b|rupee\w*|rupay\w*|rupe\w*|रुप\S*)")
# With any of these, a message that names a dish does more than pick it.
MORE_THAN_A_PICK = re.compile(
    r"\?|\b(?:is|are|does|what|which|why|how|where|show|suggest|recommend|something|remove|delete|swap|replace|change|cancel|track"
    r"|from|with|without|under|below|between|cheaper|kya|kaisa|kaisi|kitna|kitne|kahan|hata|hatao"
    r"|two|three|four|five|six|seven|eight|nine|ten|teen|char|paanch|plates)\b|क्या|कैस|कितन|हटा|कहाँ"
)
MAKE_IT = re.compile(rf"\bmake\s+(?:it|that|them|the\s+(?P<item>[\w ]+?))\s+{NUMBER}\b")
REMOVE = re.compile(r"\b(?:remove|delete|take out|hata do)\s+(?:the\s+|my\s+)?(?P<item>[\w ]+)")
SWAP = re.compile(r"\b(?:swap|replace|change)\s+(?:the\s+|my\s+)?(?P<item>[\w ]+?)\s+(?:for|with|to)\s+(?P<wanted>.+)")
SHOWN_ITEM = re.compile(r"\b(?:the\s+)?(?P<item>first|second|third|last)(?:\s+one)?\b")
# "Do" is two in Hindi, but not in "do you have".
AMOUNT = re.compile(rf"\b(?:for\s+{NUMBER}\b|{NUMBER}\s+(?!you\b|i\b|we\b|they\b|not\b)(?=[a-z]))")
# Restaurants are named like "Spice Junction 13". A limit such as "at most 30 mins" is not a name.
NUMBERED_RESTAURANT = re.compile(
    r"\b(?:from|at)\s+((?!the\b|my\b|least\b|most\b)[a-z]+\s+(?!under\b|below\b|within\b|than\b|for\b|around\b)[a-z]+\s+(\d{1,3}))\b"
    r"(?!\s*(?:rs|rupees|rupay|mins?|minutes)\b)",
    re.IGNORECASE,
)
# "The menu of Dosa Junction 7" and "what does Dosa Junction 7 serve" ask for a menu. The "Dosa" in the name is no dish.
ASKS_FOR_MENU = re.compile(r"\b(?:menu|serves?|sells?)\b", re.IGNORECASE)
RESTAURANT_WITH_NUMBER = re.compile(
    r"\b(?!menu\b)[a-z]+\s+(?!under\b|below\b|within\b|than\b|for\b|around\b)[a-z]+\s+\d{1,3}\b(?!\s*(?:rs|rupees|mins?|minutes)\b)",
    re.IGNORECASE,
)
# "Place an order for jeera rice" names a dish, so it is a new request and not a checkout.
ORDER_FOR_DISH = re.compile(
    r"\b(?:place|make|put in) (?:an|one) order (?:for|of) (?!me\b|us\b|it\b|this\b|that\b)(?:some |a |an )?([a-z ]+?)(?= from\b| under\b|[^a-z ]|$)"
)
OWN_DIET = re.compile(r"\b(?:i am|i'm|im|we are|we're|main|hum)\b.{0,20}?\b(veg|vegan|vegetarian|jain|eggetarian|shakahari)\b")
DIET_WORDS = {"veg": "veg", "vegan": "veg", "vegetarian": "veg", "shakahari": "veg", "jain": "jain", "eggetarian": "eggetarian"}
BROWSING = re.compile(r"\b(show|list|browse|what|which|menu|options)\b")

STARTS_BROWSING = re.compile(r"^\s*(?:please\s+)?(?:show|list|browse|what|which|suggest|recommend)\b")
# The words after "suggest", up to the next request: "dessert" in "suggest some dessert and add a dosa".
SUGGESTING = re.compile(r"\b(?:suggest|recommend)\b(?P<wish>.*?)(?=[,.;!?]|\b(?:and|aur|add|remove|make)\b|$)")
OPEN_NOW = re.compile(
    r"\b(?:open|available|serving)\b.{0,25}\b(?:now|night|midnight|time|late|hour|moment)\b"
    r"|\bstill open\b|\bopen restaurants?\b"
)
# "Too" also means too much, as in "too spicy".
ADDING = re.compile(r"^\s*(?:please\s+|and\s+)*add\b|\b(?:also|as well|bhi|on the side)\b|\btoo\s*[.!]*$")
ASKS_ABOUT_CART = re.compile(
    r"\b(?:did|have|has) (?:you|u|it)\b.{0,12}\badd|\bis (?:it|my|the)\b.*\bin (?:my|the) cart\b|\bwhat(?:'?s| is) in (?:my|the) cart\b"
    r"|\b(?:show|see|view|check) (?:me )?(?:my|the) cart\b|\bwhat(?:'?s| is) (?:my|the) (?:total|bill)\b"
)
# "I don't want this, something else" turns the waiting dish down. "Something else too" keeps it.
WANTS_ANOTHER = re.compile(r"\b(?:something|anything|some other|another) (?:else|different|thing|dish)\b|\b(?:kuch|koi) (?:aur|dusra|doosra)\b")
KEEPS_THE_ORDER = re.compile(r"\b(?:add|also|too|along|with (?:it|this|that)|as well|bhi|saath)\b")
# "Order the fruit custard only". In "only 2" it is about the number.
ONLY_THIS = re.compile(r"\bonly\b(?!\s+(?:\d|one|two|three|a\b))|\bsirf\b|\bnothing else\b")
SURPRISE = re.compile(r"\b(?:surprise me(?: with)?|you (?:choose|decide|pick)|anything (?:is fine|works|will do))\b")

SIMPLE_COMMANDS: list[tuple[Action, re.Pattern[str]]] = [
    ("cancel_order", re.compile(r"\bcancel\b.*\border\b")),
    ("track", re.compile(r"\b(track|status|where is|where's|kahan hai|kahan)\b")),
    ("clear_cart", re.compile(r"\b(clear|empty)\b.*\bcart\b|\bstart over\b")),
    ("checkout", re.compile(r"\b(checkout|check out|place (my|the) order|order now)\b")),
    ("reorder_usual", re.compile(r"\b(?:my|the) usual\b|\bsame as (?:last time|before)\b")),
    ("question", re.compile(r"^\s*(?:is (?:it|this|that)|does (?:it|this|that)|why|how (?:much|spicy|big))\b")),
    ("smalltalk", re.compile(r"^\s*(hi|hello|hey|namaste|thanks|thank you)\b[\s!.]*$")),
]


def read_number(text: str) -> int:
    """Turn "two" or "2" into 2."""
    return NUMBER_WORDS.get(text) or int(text)


def find_stated_allergens(message: str) -> set[str]:
    """Allergens in phrases such as "no peanuts", "gluten free" and "allergic to soy"."""
    allergens = set(split_query(message).unwanted_allergens)
    for match in ALLERGIC_TO.finditer(message.lower()):
        for word in get_words(match.group(1)):
            allergens |= ALLERGEN_WORDS.get(word, set())
    for match in HINDI_WARNING.finditer(message.lower()):
        # Speech becomes text with odd spellings, such as "moonfilis" for "moongfali", so a close match counts.
        word = match.group(1) or match.group(2)
        close = get_close_matches(word, HINDI_ALLERGENS, n=1, cutoff=0.7 if len(word) > 5 else 0.9)
        allergens |= {HINDI_ALLERGENS[name] for name in close} | next(
            (ALLERGEN_WORDS[name] for name in get_words(word) if name in ALLERGEN_WORDS), set()
        )
    return allergens


def find_wanted_allergens(message: str) -> set[str]:
    """Allergens the user asks for, as in "a masala dosa with peanuts"."""
    text = re.sub(r"['’]", "", message.lower())
    if MAY_BE_WARNING.search(text) or not WANTS_IT.search(text):
        return set()
    return set().union(*(ALLERGEN_WORDS.get(word, set()) for word in get_words(text)))


def find_stated_diet(message: str) -> str | None:
    """The diet in "I am vegetarian". "Veg biryani" is about one dish, so it doesn't count."""
    match = OWN_DIET.search(message.lower().replace("’", "'"))
    return DIET_WORDS[match.group(1)] if match else None


def find_several_dishes(message: str) -> list[CartChange]:
    """The dishes in "2 pav bhaji and a dabeli". "Dosa or idli" is a choice, so it doesn't count."""
    text = message.lower()
    names = find_dish_names(text)
    is_list = re.search(r"\b(and|aur|also|plus|with)\b|[,&+]", text)
    is_choice = re.search(r"\b(or|ya|not|no|instead)\b", text)
    if len(names) < 2 or not is_list or is_choice:
        return []
    if re.search(r"\b(make|change|swap|replace)\b", text):
        # Without the model it isn't clear which dish each word belongs to.
        return []
    do = "remove" if REMOVE.search(text) else "add"
    changes = []
    for name in names:
        amount = re.search(rf"\b{NUMBER}\s+(?:x\s+)?{re.escape(name)}", text)
        changes.append(CartChange(do=do, dish=name, quantity=read_number(amount.group(1)) if amount else None))
    return changes


def keep_suggestions_out_of_cart(changes: list[CartChange], message: str) -> list[CartChange]:
    """Turn "add" into "suggest" for a dish the user only wanted ideas for, in case the model mixed them up."""
    wishes = [get_words(fix_spelling(match["wish"])) for match in SUGGESTING.finditer(message.lower())]
    return [
        change.model_copy(update={"do": "suggest"})
        if change.do == "add" and any(get_words(change.dish) <= wish for wish in wishes)
        else change
        for change in changes
    ]


def restore_restaurant_number(name: str | None, message: str) -> str | None:
    """Put back a name or number the model dropped, or "Spice House 7" would find "Spice House 64"."""
    named = NUMBERED_RESTAURANT.search(message)
    if not name:
        return named.group(1) if named else name
    match = re.search(rf"\b{re.escape(name.strip())}\s+\d+\b", message, re.IGNORECASE)
    return match.group() if match else name


def find_menu_wanted(message: str) -> str | None:
    """The restaurant whose menu the user wants to see."""
    named = RESTAURANT_WITH_NUMBER.search(message) if ASKS_FOR_MENU.search(message) else None
    return named.group() if named else None


def correct_intent(intent: Intent, message: str) -> Intent:
    """Fix the mistakes models make most: a missed budget, time limit or "show me", and an invented diet."""
    if (restaurant_name := find_menu_wanted(message)) and not find_dish_names(message):
        return Intent(
            action="find_food",
            just_browsing=True,
            restaurant_name=restaurant_name,
            max_total=intent.max_total,
            stated_diet=find_stated_diet(message),
            stated_allergens=intent.stated_allergens,
        )
    rules = parse_without_model(message)
    diet = find_stated_diet(message)
    search_text = intent.search_text
    surprise_me = intent.surprise_me or bool(SURPRISE.search(message.lower()))
    if surprise_me and search_text:
        search_text = SURPRISE.sub(" ", search_text.lower()).strip()
    if intent.stated_diet in {"veg", "jain"} and diet is None and re.search(r"\b(veg|jain)", message.lower()):
        # The diet word describes the dish, so search for it instead of remembering it for the whole chat.
        if not re.search(r"\b(veg|jain)", (search_text or "").lower()):
            search_text = f"{search_text or ''} {intent.stated_diet}".strip()
    action = intent.action
    if action == "checkout" and (ordered := ORDER_FOR_DISH.search(message.lower())):
        action = "find_food"
        search_text = search_text or ordered.group(1)
    if NO_ONION_GARLIC.search(message.lower()) and "jain" not in (search_text or "").lower():
        search_text = f"{search_text or ''} jain".strip()
    if search_text:
        search_text = fix_spelling(search_text)
    change_wanted = intent.change_wanted
    if action == "swap" and (dish := find_swap_dish(message)):
        # "Change it to pav bhaji" names the new dish, so it is not a wish for something spicier.
        search_text, change_wanted = dish, None
    is_adding = action == "find_food" and bool(ADDING.search(message.lower()))
    changes = intent.changes or find_several_dishes(message)
    changes = [change.model_copy(update={"dish": keep_dish_only(change.dish)}) for change in changes]
    changes = keep_suggestions_out_of_cart(changes, message)
    wants_ideas = bool(STARTS_BROWSING.search(message.lower()) or SUGGESTING.search(message.lower()))
    if changes:
        # In "add a dosa and suggest a dessert" the dosa is still an order.
        wants_ideas = all(change.do == "suggest" for change in changes) or (wants_ideas and len(changes) == 1)
        search_text = search_text or changes[0].dish
    # The steps for one removal or one new number read these fields.
    is_correction = action == "swap" and len(find_dish_names(message)) == 2 and len(find_wanted_dish_names(message)) == 1
    only = changes[0] if len(changes) == 1 and changes[0].do in {"remove", "set"} else None
    price_range = find_price_range(message) or (None, None)
    prices = {int(first or second) for first, second in MENTIONED_PRICE.findall(message.lower())}
    changes = [change.model_copy(update={"quantity": None}) if change.quantity in prices else change for change in changes]
    max_total = price_range[1] or intent.max_total or rules.max_total
    amounts = (intent.quantity, only.quantity if only else None, rules.quantity)
    # In "200 rupay ke andar" the number is the budget. Read as 200 portions, every dish would be too expensive.
    # The 13 in "from Spice Junction 13" is not 13 portions either.
    named = NUMBERED_RESTAURANT.search(message)
    not_amounts = {None, max_total, *price_range, *prices, int(named.group(2)) if named else None}
    quantity = next((amount for amount in amounts if amount not in not_amounts), None)
    return intent.model_copy(
        update={
            "action": "add" if is_adding else action,
            "changes": changes,
            # In "pani puri, not dosa" the dosa is whatever is in the cart, even if its name was misheard.
            "refers_to_item": None if is_correction else intent.refers_to_item or (only.dish if only else None),
            "just_browsing": intent.just_browsing or wants_ideas,
            "max_total": max_total,
            "max_eta_minutes": intent.max_eta_minutes or rules.max_eta_minutes,
            "quantity": quantity,
            # A model can take "with peanuts" for an allergy.
            "stated_allergens": [name for name in intent.stated_allergens if name not in find_wanted_allergens(message)],
            "stated_diet": diet,
            "search_text": search_text,
            "change_wanted": change_wanted,
            "restaurant_name": restore_restaurant_number(intent.restaurant_name, message),
            "surprise_me": surprise_me,
        }
    )


def find_named_pick(message: str, shown_dishes: list[dict[str, Any]]) -> Intent | None:
    """The order for one dish from the list, as in "okay, get the pani puri special for 92 rupees".

    No model is needed, so none can lose the choice. Anything more complicated returns None and goes to the model.
    """
    text = message.lower()
    names = find_wanted_dish_names(text)
    if len(names) != 1 or list_limits(text) or find_stated_allergens(text) or NUMBERED_RESTAURANT.search(text):
        return None
    named = [dish for dish in shown_dishes if get_words(names[0]) <= get_words(dish["name"])]
    if len(named) > 1:
        # Two versions are on the list, so only one that was said in full is clear.
        named = [dish for dish in named if get_words(dish["name"]) <= get_words(text)]
    if len(named) != 1:
        return None
    text = re.sub(rf"\b{named[0]['price']}\b", " ", MENTIONED_PRICE.sub(" ", DO_IS_NOT_TWO.sub(r"\1", text)))
    amount = re.search(rf"\b{NUMBER}\s+(?:plates?\s+)?(?:of\s+)?{names[0]}", text)
    if amount:
        text = text.replace(amount.group(), " ")
    if MORE_THAN_A_PICK.search(text) or re.search(r"\d", text):
        return None
    return Intent(
        action="add" if ADDING.search(text) else "find_food",
        refers_to_item=str(shown_dishes.index(named[0]) + 1),
        quantity=read_number(amount.group(1)) if amount else None,
    )


def find_swap_dish(message: str) -> str | None:
    """The new dish in "swap the dosa for pav bhaji" or "I said pav bhaji, not dosa"."""
    wanted = find_wanted_dish_names(message)
    if len(wanted) == 1 and len(find_dish_names(message)) == 2:
        return wanted[0]
    match = SWAP.search(message.lower())
    names = find_dish_names(fix_spelling(match["wanted"])) if match else []
    return names[0] if names else None


def read_bare_number(message: str) -> int | None:
    """The number in an answer such as "10" or "two please"."""
    match = re.fullmatch(rf"{NUMBER}(?:\s+(?:please|portions?|plates?))?[.!]?", message.lower().strip())
    return read_number(match.group(1)) if match else None


def read_change_wanted(text: str) -> str | None:
    """What should be different about the new dish in a swap."""
    if re.search(r"\b(less spicy|milder|mild|not spicy)\b", text):
        return "less_spicy"
    if re.search(r"\b(spicier|more spicy|spicy)\b", text):
        return "spicier"
    if re.search(r"\b(cheaper|less expensive)\b", text):
        return "cheaper"
    return None


def read_cart_change(text: str) -> Intent | None:
    """Recognise changes to dishes that are already in the cart."""
    if match := SWAP.search(text):
        change = read_change_wanted(match["wanted"])
        wanted_dish = None if change else match["wanted"]
        return Intent(action="swap", refers_to_item=match["item"], change_wanted=change, search_text=wanted_dish)
    if match := MAKE_IT.search(text):
        quantity = read_number(match.group(match.lastindex or 0))
        return Intent(action="change_quantity", refers_to_item=match["item"], quantity=quantity)
    if match := REMOVE.search(text):
        return Intent(action="remove", refers_to_item=match["item"])
    return None


def parse_without_model(message: str) -> Intent:
    """Fill the form with rules. Anything not recognised is treated as a search for food."""
    text = message.lower().strip()
    for action, pattern in SIMPLE_COMMANDS:
        if pattern.search(text):
            return Intent(action=action)
    if cart_change := read_cart_change(text):
        return cart_change
    if MONEY.search(text) and not find_dish_names(text):
        return Intent(action="other")

    limits = split_query(text)
    without_limits = PRICE_LIMIT.sub(" ", PRICE_RANGE.sub(" ", DELIVERY_TIME.sub(" ", text)))
    without_limits = DO_IS_NOT_TWO.sub(r"\1", MENTIONED_PRICE.sub(" ", without_limits))
    amount = AMOUNT.search(without_limits)
    shown_item = SHOWN_ITEM.search(text)
    return Intent(
        action="find_food",
        just_browsing=bool(BROWSING.search(text)),
        search_text=AMOUNT.sub(" ", without_limits).strip()[:200],
        max_total=limits.max_price or None,
        max_eta_minutes=limits.max_eta_minutes or None,
        quantity=min(read_number(amount.group(1) or amount.group(2)), 1000) if amount else None,
        is_large_group=amount is None and bool(re.search(r"\b(office|party|team)\b", text)),
        refers_to_item=shown_item["item"] if shown_item else None,
        stated_diet=find_stated_diet(text),
    )
