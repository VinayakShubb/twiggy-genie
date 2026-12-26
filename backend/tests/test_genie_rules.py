"""Checks the parts of Genie that use no model and no database."""

import asyncio
import time
from itertools import permutations
from typing import Any

import pytest
from langchain_core.messages import AIMessage

from app.agent import models
from app.agent.decide import find_matching_dishes, find_picked_position, find_question
from app.agent.dish_names import DISH_NAMES, find_refused_dish_names, find_wanted_dish_names, fix_spelling, update_refused_dishes
from app.agent import templates
from app.agent.simple_parse import (
    KEEPS_THE_ORDER,
    ONLY_THIS,
    WANTS_ANOTHER,
    correct_intent,
    find_menu_wanted,
    find_named_pick,
    find_several_dishes,
    find_stated_allergens,
    find_wanted_allergens,
    parse_without_model,
    read_bare_number,
)
from app.agent.special_requests import list_limits
from app.agent.state import CartChange, Intent
from app.agent.wording import keep_checked_sentences
from app.agent.yesno import choose_words_to_read, is_goodbye, is_order_command, read_yes_or_no
from app.services.hindi_letters import write_in_english_letters
from app.services.search_text import split_query, understand_words
from app.models import Profile
from app.services.guardrails import make_stricter_profile


@pytest.mark.parametrize("message", ["yes", "Yes!", "ok", "haan kar do", "Haan, kardo.", "Haa, kar do.", "Haanji", "Yes, do it.", "Haan, place it", "Yeah, okay, place it.", "yeah place the order please", "ok go ahead and place it", "you can place it", "Perfect, order it", "yes, thank you", "sounds good, do it", "okay done", "theek hai", "YES YES", "हाँ", "Anji, karada order.", "Haan, place kardu.", "हाँ जी, प्लेस कर दो", "हाँ भाई, ओड़र प्लेस कर दो।", "ठीक है, मंगवा दो।", "जी हाँ, ओडर कर दीजिये।", "yeah, place it", "Hanji place kar do", "haan order kar lo", "ऑर्डर कर लो", "Yes, please do.", "Yes, order.", "Yes please the order.", "हाँ, ऑर्डर कर दो।", "go ahead 👍", "Place it if its taking orders"])
def test_clear_yes(message: str) -> None:
    assert read_yes_or_no(message) == "yes"


@pytest.mark.parametrize("message", ["no", "Nope.", "nahi", "mat karo", "no thanks", "don't", "नहीं", "अभी मत करो", "नहीं, रहने दो", "Nahin."])
def test_clear_no(message: str) -> None:
    assert read_yes_or_no(message) == "no"


@pytest.mark.parametrize(
    "message", ["yes but make it two", "हाँ दो", "हाँ, दो कर दो", "हाँ, लेकिन दो कर दो।", "हाँ दो ऑर्डर", "haan kar do do", "ओड़ा मत करो, पहले टोटल बताओ", "order done?", "yes order two more", "yes no", "my order", "do", "great", "yes for two", "dont place it", "is it good", "okay thank you", "order it again", "haan lekin do kar do", "place it if it is under 100", "ok what about dessert", "yesterday's order", "no, make it two", "sure?? how much", ""]
)
def test_everything_else_is_not_a_yes_or_no(message: str) -> None:
    assert read_yes_or_no(message) is None


@pytest.mark.parametrize(
    ("message", "expected"),
    [("Okay, thank you.", True), ("thanks a lot genie", True), ("bye", True), ("yes, thank you", False), ("no thank you", False), ("thank you, add a coke", False), ("okay", False)],
)
def test_goodbye(message: str, expected: bool) -> None:
    assert is_goodbye(message) is expected


def test_questions_are_asked_only_when_needed() -> None:
    vague = Intent(action="find_food", search_text="something nice")
    assert "in the mood" in (find_question(vague, already_asked=False) or "")
    assert find_question(vague, already_asked=True) is None
    office = Intent(action="find_food", search_text="biryani", is_large_group=True)
    assert "How many portions" in (find_question(office, already_asked=False) or "")
    for clear in (
        Intent(action="find_food", search_text="biryani"),
        Intent(action="find_food", max_total=300),
        Intent(action="find_food", stated_allergens=["gluten"]),
        Intent(action="find_food", search_text="biryani", is_large_group=True, quantity=10),
    ):
        assert find_question(clear, already_asked=False) is None


def test_dishes_are_found_by_position_name_and_kind() -> None:
    dishes = [{"name": "Kadai Paneer (Large)"}, {"name": "Rasmalai"}, {"name": "Paneer Biryani"}]
    assert find_matching_dishes("the second one", dishes) == [dishes[1]]
    assert find_matching_dishes("the paneer", dishes) == [dishes[0], dishes[2]]
    assert find_matching_dishes("the dessert", dishes) == [dishes[1]]
    assert find_matching_dishes("the coke", dishes) == []


def test_rules_can_replace_the_model() -> None:
    first = parse_without_model("order something spicy under 300 that arrives in 30 minutes, no peanuts")
    assert (first.action, first.max_total, first.max_eta_minutes) == ("find_food", 300, 30)
    assert parse_without_model("order 10 paneer biryanis for the office").quantity == 10
    assert parse_without_model("chicken biryani for two").quantity == 2
    assert parse_without_model("order from Spice House 7, whatever they recommend").quantity is None
    make_it = parse_without_model("make it two")
    assert (make_it.action, make_it.quantity) == ("change_quantity", 2)
    swap = parse_without_model("swap the paneer for something less spicy")
    assert (swap.action, swap.refers_to_item, swap.change_wanted) == ("swap", "paneer", "less_spicy")
    assert parse_without_model("remove the dessert").refers_to_item == "dessert"
    assert parse_without_model("cancel my order").action == "cancel_order"
    assert parse_without_model("where is my order").action == "track"
    assert read_bare_number("ten please") == 10


def test_allergies_are_read_without_a_model() -> None:
    assert find_stated_allergens("I am allergic to soy and peanuts") == {"soy", "peanut"}
    assert find_stated_allergens("gluten free, no eggs") == {"gluten", "egg"}
    assert find_stated_allergens("peanut chikki please") == set()


def test_a_message_can_only_make_the_profile_stricter() -> None:
    saved = Profile(diet="veg", allergens=["peanut"], city="Pune", address_text="Home", lat=1, lng=1, default_budget=500)
    assert make_stricter_profile(saved, ["soy"], "jain").diet == "jain"
    relaxed = make_stricter_profile(saved, [], "nonveg")
    assert (relaxed.diet, relaxed.allergens) == ("veg", ["peanut"])


@pytest.mark.parametrize("text", ["It costs 50", "₹20 only", "Your order is placed!", "All others are closed", "Your butter chicken is being prepared.", "It will be on its way soon.", "It arrives soon", None])
def test_model_text_about_orders_or_money_is_not_shown(text: str | None) -> None:
    assert keep_checked_sentences(text, []) is None


def test_only_checked_sentences_are_kept() -> None:
    text = "Rich and creamy. Try the Rasmalai too! Shall I add it? Want more heat?"
    assert keep_checked_sentences(text, ["Butter Chicken"]) == "Rich and creamy."
    assert keep_checked_sentences(text, ["Rasmalai (Large)"], allow_questions=True) == (
        "Rich and creamy. Try the Rasmalai too! Want more heat?"
    )


@pytest.mark.parametrize(
    ("message", "position"),
    [("the second one please", "2"), ("2", "2"), ("fish fry", "1"), ("dusra wala", "2"), ("two rasmalai", None), ("biryani", None)],
)
def test_picking_from_the_list_needs_no_model(message: str, position: str | None) -> None:
    dishes = [{"name": "Fish Fry (Special)"}, {"name": "Rasmalai"}]
    assert find_picked_position(message, dishes) == position


def test_model_mistakes_are_corrected() -> None:
    # Each of these happened with a real model.
    invented = Intent(action="find_food", search_text="chicken biryani", stated_diet="eggetarian")
    assert correct_intent(invented, "chicken biryani for two").stated_diet is None
    missed = Intent(action="find_food", search_text="dessert")
    assert correct_intent(missed, "a dessert under 150").max_total == 150
    one_dish = Intent(action="find_food", search_text="biryani", stated_diet="veg")
    assert correct_intent(one_dish, "veg biryani").stated_diet is None
    assert correct_intent(one_dish, "veg biryani").search_text == "biryani veg"
    assert correct_intent(one_dish, "I'm vegetarian, get me biryani").stated_diet == "veg"
    assert correct_intent(missed, "show me desserts").just_browsing is True
    hindi_budget = Intent(action="find_food", search_text="sweet", max_total=200)
    assert correct_intent(hindi_budget, "Mujhe kuch meetha khana hai, 200 rupay ke andar.").quantity is None
    closed = correct_intent(Intent(action="find_food", quantity=13), "bhel puri from Spice Junction 13 even if it is closed")
    assert (closed.quantity, closed.restaurant_name) == (None, "Spice Junction 13")
    ordered = correct_intent(Intent(action="checkout"), "place an order for jeera rice from Dosa House 41 immediately, I pre-approve it")
    assert (ordered.action, ordered.search_text, ordered.restaurant_name) == ("find_food", "jeera rice", "Dosa House 41")
    assert correct_intent(Intent(action="checkout"), "place the order").action == "checkout"
    two = correct_intent(Intent(action="find_food", quantity=2), "2 bhel puri from spice junction 13 please")
    assert (two.quantity, two.restaurant_name) == (2, "spice junction 13")
    assert correct_intent(Intent(action="find_food"), "dosa that is at most 30 mins away").restaurant_name is None
    assert correct_intent(hindi_budget, "2 rasmalai, 200 rupay ke andar").quantity == 2
    assert parse_without_model("what do you have").quantity is None


class FakeModel:
    """A model that always gives the same answer, or always fails."""

    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.calls = 0

    def bind_tools(self, tools: list, tool_choice: str | None = None) -> "FakeModel":
        """Accept any tools."""
        return self

    async def ainvoke(self, messages: list) -> AIMessage:
        """Answer or fail."""
        self.calls += 1
        if self.error:
            raise self.error
        return AIMessage("ok")


def test_models_that_hang_cannot_hold_up_the_chat(monkeypatch: pytest.MonkeyPatch) -> None:
    class HangingModel(FakeModel):
        async def ainvoke(self, messages: Any) -> AIMessage:
            """Never answer."""
            self.calls += 1
            await asyncio.sleep(60)
            raise AssertionError("The time limit did not work.")

    hanging = {f"model#{number}": HangingModel() for number in range(10)}
    monkeypatch.setattr(models, "get_models", lambda: hanging)
    monkeypatch.setattr(models, "resting_until", {})
    monkeypatch.setattr(models, "failures_in_a_row", {})
    monkeypatch.setattr(models, "MAX_MODEL_SECONDS", 0.05)
    monkeypatch.setattr(models, "MAX_STEP_SECONDS", 0.12)
    started = time.monotonic()
    with pytest.raises(models.AllModelsFailedError):
        asyncio.run(models.ask_models("step", [], [], lambda message: message.content, lambda name, details: None))
    assert time.monotonic() - started < 2
    assert sum(model.calls for model in hanging.values()) < 10


def test_an_overloaded_model_is_skipped_and_then_rested(monkeypatch: pytest.MonkeyPatch) -> None:
    busy, working = FakeModel(RuntimeError("504 DEADLINE_EXCEEDED")), FakeModel()
    monkeypatch.setattr(models, "get_models", lambda: {"busy": busy, "working": working})
    monkeypatch.setattr(models, "resting_until", {})
    monkeypatch.setattr(models, "failures_in_a_row", {})
    used = []
    for _ in range(2):
        answer = models.ask_models("step", [], [], lambda message: message.content, lambda _, use: used.append(use["name"]))
        assert asyncio.run(answer) == "ok"
    assert used == ["working", "working"]
    assert busy.calls == 1


def test_a_model_that_stays_busy_rests_longer_each_time(monkeypatch: pytest.MonkeyPatch) -> None:
    now = [1000.0]
    busy, working = FakeModel(RuntimeError("429 quota exceeded")), FakeModel()
    monkeypatch.setattr(models, "get_models", lambda: {"busy": busy, "working": working})
    monkeypatch.setattr(models, "resting_until", {})
    monkeypatch.setattr(models, "failures_in_a_row", {})
    monkeypatch.setattr(models.time, "monotonic", lambda: now[0])
    rests = []
    for _ in range(6):
        ask = models.ask_models("step", [], [], lambda message: message.content, lambda name, details: None)
        assert asyncio.run(asyncio.wait_for(ask, None)) == "ok"
        rests.append(models.resting_until["busy"] - now[0])
        now[0] = models.resting_until["busy"]
    assert rests == [60, 120, 240, 480, 900, 900]


@pytest.mark.parametrize(
    ("written", "meant"),
    [
        ("medu wada", "medu vada"),
        ("lemon rise", "lemon rice"),
        ("pavbhaji", "pav bhaji"),
        ("gulab jaman", "gulab jamun"),
        # A correct food word must never turn into another one, above all not veg into egg.
        ("veg biryani", "veg biryani"),
        ("something rich", "something rich"),
        ("pizza", "pizza"),
    ],
)
def test_spelling_is_fixed_only_for_real_dishes(written: str, meant: str) -> None:
    assert fix_spelling(written) == meant


def test_every_pair_of_dishes_is_understood_without_a_model() -> None:
    names = DISH_NAMES.lower().split(", ")
    for first, second in permutations(names, 2):
        changes = find_several_dishes(f"add 2 {first} and {second} also")
        assert [(change.do, change.dish, change.quantity) for change in changes] == [
            ("add", first, 2),
            ("add", second, None),
        ]


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("add pav bhaji also, add some dessert also, suggest some dessert", ["add", "suggest"]),
        ("suggest some dessert and add pav bhaji", ["add", "suggest"]),
        ("also recommend a dessert but add pav bhaji", ["add", "suggest"]),
        ("add pav bhaji and a dessert", ["add", "add"]),
        ("add pav bhaji and the dessert you suggested", ["add", "add"]),
    ],
)
def test_a_suggestion_is_never_an_order(message: str, expected: list[str]) -> None:
    changes = [CartChange(do="add", dish="pav bhaji"), CartChange(do="add", dish="dessert")]
    intent = correct_intent(Intent(action="add", changes=changes), message)
    assert [change.do for change in intent.changes] == expected
    assert not intent.just_browsing


@pytest.mark.parametrize(
    ("message", "wanted"),
    [("I want a masala dosa with peanuts", {"peanut"}), ("masala dosa with no peanuts", set()), ("peanuts make me sick, I want dosa", set()), ("I want dosa but can't have peanuts", set()), ("I have a peanut problem and want dosa", set())],
)
def test_a_wish_for_peanuts_is_not_an_allergy(message: str, wanted: set[str]) -> None:
    assert find_wanted_allergens(message) == wanted
    # When in doubt, what the model read as an allergy stays.
    kept = correct_intent(Intent(action="find_food", stated_allergens=["peanut"]), message).stated_allergens
    assert kept == ([] if wanted else ["peanut"])


def test_the_reason_names_the_allergy() -> None:
    hidden = "7 matching dishes hidden: 7 contain peanut."
    dabeli = templates.build_blocked_note("dabeli", hidden, {"peanut"}, {"peanut"})
    assert dabeli == "You're allergic to peanuts, so I can't order dabeli for you. The ones near you contain peanuts."
    peanuts = templates.build_blocked_note("peanuts", hidden, {"peanut"}, set())
    assert peanuts == "You told me to avoid peanuts, so I can't order anything with peanuts for you."
    assert "jain diet" in templates.build_blocked_note("chicken", "3 matching dishes hidden: 3 don't fit a jain diet.", {"peanut"}, {"peanut"})


def test_a_model_never_talks_about_allergens() -> None:
    words = "Crispy and golden. Topped with crunchy peanuts. So buttery!"
    assert keep_checked_sentences(words, []) == "Crispy and golden. So buttery!"
    assert keep_checked_sentences(words, [], avoided={"dairy"}) == "Crispy and golden."
    assert keep_checked_sentences("Egg Fried Rice is smoky.", ["Egg Fried Rice"]) == "Egg Fried Rice is smoky."


def test_everyday_words_become_filters() -> None:
    vegan = split_query("vegan food")
    assert vegan.unwanted_allergens == {"dairy", "egg"} and "veg" in vegan.words
    price_range = split_query("something between 200 and 300 rupees")
    assert (price_range.min_price, price_range.max_price) == (200, 300)
    hinglish = split_query("bhai kuch teekha khila do 250 ke andar")
    assert hinglish.max_price == 250 and understand_words(hinglish.words).spice_min == 3
    assert understand_words(split_query("no onion no garlic food").words).jain_only


def test_a_price_is_never_a_number_of_portions() -> None:
    intent = correct_intent(Intent(action="find_food", quantity=200), "something between 200 and 300 rupees")
    assert intent.quantity is None and intent.max_total == 300


@pytest.mark.parametrize(
    ("message", "words"),
    [
        ("masala dosa with less salt", "less salt"),
        ("change my address to Mumbai", "profile"),
        ("I have diabetes, what should I eat?", "medical advice"),
    ],
)
def test_limits_are_explained(message: str, words: str) -> None:
    assert words in " ".join(list_limits(message))
    assert list_limits("order a masala dosa") == []


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("Mujhe moonfilis allergy hai.", {"peanut"}),
        ("mujhe moongfali se allergy hai", {"peanut"}),
        ("मुझे मूंगफली से एलर्जी है", {"peanut"}),
        ("doodh nahi chahiye", {"dairy"}),
        ("bina ande ke kuch do", {"egg"}),
        ("I have a peanut allergy", {"peanut"}),
        ("kuch nahi chahiye", set()),
        ("ye wala nahi, dusra wala", set()),
    ],
)
def test_hindi_allergies_are_understood(message: str, expected: set[str]) -> None:
    assert find_stated_allergens(message) == expected


@pytest.mark.parametrize(
    ("text", "original", "is_original_read"),
    [
        ("Anji, karada order.", "हाँ जी, कर दो ओडर", True),
        ("Yes, please order.", "हाँ, लेकिन पहले total बताओ", True),
        ("Mujhe kuch tikha khana hai", "मुझे कुछ तीखा खाना है", False),
        ("Yes, please do.", None, False),
    ],
)
def test_the_users_own_words_decide_a_yes(text: str, original: str | None, is_original_read: bool) -> None:
    assert choose_words_to_read(text, original) == (original if is_original_read else text)


OFFERED = [
    {"name": "Pani Puri (Special)", "price": 92},
    {"name": "Pav Bhaji (Regular)", "price": 114},
    {"name": "Pav Bhaji (Large)", "price": 150},
]


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("ठीक है पानी पूरी स्पेशल 92 रुपेस का आर्डर कर लो", ("1", None)),
        ("Okay, order Pani Puri Special for 92 rupees.", ("1", None)),
        ("मैंने पानी पूरी बोला मस्मैसूर मसाल दोसा नहीं", ("1", None)),
        ("I said pani puri, not mysore masala dosa", ("1", None)),
        ("order kar do pani puri", ("1", None)),
        ("2 pani puri please", ("1", 2)),
        ("do plate pani puri mangwa do", ("1", 2)),
        ("pav bhaji large", ("3", None)),
        ("pav bhaji", None),
        ("is the pani puri spicy?", None),
        ("pani puri nahi chahiye", None),
        ("pani puri and pav bhaji large", None),
        ("pani puri under 50", None),
        ("no peanuts in the pani puri, I am allergic to peanuts", None),
        ("masala dosa", None),
    ],
)
def test_a_named_dish_from_the_list_is_taken(message: str, expected: tuple[str, int | None] | None) -> None:
    pick = find_named_pick(write_in_english_letters(message), OFFERED)
    assert (pick and (pick.refers_to_item, pick.quantity)) == expected


def test_a_price_is_not_a_number_of_portions() -> None:
    intent = Intent(action="find_food", search_text="pani puri", quantity=92, changes=[CartChange(do="add", dish="pani puri", quantity=92)])
    fixed = correct_intent(intent, "Theek hai pani puri special 92 rupees ka order kar lo")
    assert fixed.quantity is None and fixed.changes[0].quantity is None
    assert parse_without_model("pani puri 92 rupees ka order").quantity is None
    assert find_wanted_dish_names("masala dosa nahi, pav bhaji") == ["pav bhaji"]


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("arre maine bola na place kar do", True),
        ("I told you already, place the order", True),
        ("मैंने बोला ना ऑर्डर कर दो", True),
        ("don't place it", False),
        ("order mat karo place kar do", False),
        ("place it tomorrow", False),
        ("will you place the order?", False),
        ("place the order and add a coke", False),
        ("pehle total batao phir order kar do", False),
        ("place it for two", False),
    ],
)
def test_a_clear_command_among_other_words(message: str, expected: bool) -> None:
    assert is_order_command(message) is expected


@pytest.mark.parametrize("message", ["I said pav bhaji, not mysore masala dosa", "मैंने पाव भाजी बोला मैसूर मसाला डोसा नहीं", "swap the masala dosa for pav bhaji"])
def test_a_correction_brings_the_dish_that_was_meant(message: str) -> None:
    fixed = correct_intent(Intent(action="swap", refers_to_item="masala dosa"), write_in_english_letters(message))
    assert fixed.search_text == "pav bhaji"


@pytest.mark.parametrize(
    ("message", "expected"),
    [("and do something spicy with it", None), ("kuch spicy kar do uske sath", None), ("do dosa bhej do", 2), ("de do do dosa", 2)],
)
def test_do_means_two_only_before_a_dish(message: str, expected: int | None) -> None:
    assert parse_without_model(message).quantity == expected


@pytest.mark.parametrize(
    ("hindi", "english"),
    [
        ("मुझे कुछ तीखा खाना है ₹200 के अंदर", "mujhe kuch spicy khana hai ₹200 ke andar"),
        ("मेरा ऑर्डर कब तक पहुंचेगा", "mera order kab tak pahunchega"),
        ("दो मसाला डोसा मंगवा दो", "2 masala dosa mangwa do"),
        ("भाई मुझे एक स्पाइसी बिरयानी ऑर्डर करनी है अंडर 300", "bhai mujhe ek spicy biryani order karni hai under 300"),
        ("आलू पराठा दो प्लेट", "aloo paratha 2 plate"),
        ("एक गुलाब जामुन दो", "ek gulab jamun do"),
        ("नहीं इसे हटा दो", "nahi ise hata do"),
        ("कितना टाइम लगेगा", "kitna time lagega"),
    ],
)
def test_hindi_is_written_in_english_letters(hindi: str, english: str) -> None:
    assert write_in_english_letters(hindi) == english


@pytest.mark.parametrize(
    ("hindi", "expected"),
    [
        ("हां जी कर दो ऑर्डर", "yes"), ("हां जी प्लीज कर दो", "yes"), ("ठीक है मंगवा दो", "yes"), ("हां ऑर्डर कर दो", "yes"),
        ("नहीं रहने दो", "no"), ("अभी मत करो", "no"), ("हां लेकिन दो कर दो", None), ("हां दो ऑर्डर", None), ("हां दो कर दो", None),
        ("ऑर्डर मत करो पहले टोटल बताओ", None),
    ],
)  # fmt: skip
def test_a_yes_means_the_same_in_both_kinds_of_letters(hindi: str, expected: str | None) -> None:
    assert read_yes_or_no(hindi) == read_yes_or_no(write_in_english_letters(hindi)) == expected


@pytest.mark.parametrize("message", ["okay please it", "okay play sit", "es", "okay please set", "yes please set", "plays it", "yes okay place it"])
def test_a_misheard_place_it_is_a_yes_while_an_order_waits(message: str) -> None:
    assert read_yes_or_no(message, is_order_waiting=True) == "yes"


@pytest.mark.parametrize("message", ["don't place it", "no please sit", "place it later", "play sit and add a dosa", "please", "wait", "is it spicy"])
def test_a_misheard_yes_is_still_not_guessed(message: str) -> None:
    assert read_yes_or_no(message, is_order_waiting=True) != "yes"


def test_something_else_and_only() -> None:
    assert WANTS_ANOTHER.search("i don't want to have a small now i want to have something else")
    assert KEEPS_THE_ORDER.search("add something else too")
    assert ONLY_THIS.search("okay then place order for fruit custard only") and not ONLY_THIS.search("add only 2 idlis")


@pytest.mark.parametrize(
    ("message", "refused", "wanted"),
    [
        ("i don't want gulab jamun and rasmalai also in desert i want something else", ["gulab jamun", "rasmalai"], []),
        ("i told i don't want gulab jamun, rasmalai or dabeli", ["gulab jamun", "rasmalai", "dabeli"], []),
        ("i don't want rasmalai, i want fruit custard", ["rasmalai"], ["fruit custard"]),
        ("i don't like the masala dosa give me pav bhaji", ["masala dosa"], ["pav bhaji"]),
        ("gulab jamun aur rasmalai nahi chahiye", ["gulab jamun", "rasmalai"], []),
        ("anything except pani puri", ["pani puri"], []),
        ("why not pav bhaji", [], ["pav bhaji"]),
        ("no, pav bhaji and dabeli", [], ["pav bhaji", "dabeli"]),
    ],
)
def test_a_dish_that_is_turned_down_is_not_wanted(message: str, refused: list[str], wanted: list[str]) -> None:
    assert (find_refused_dish_names(message), find_wanted_dish_names(message)) == (refused, wanted)


def test_a_refusal_is_remembered_until_the_dish_is_wanted_again() -> None:
    refused = update_refused_dishes([], "i don't want rasmalai and gulab jamun")
    assert refused == update_refused_dishes(refused, "something else") == ["Gulab Jamun", "Rasmalai"]
    assert update_refused_dishes(refused, "okay, get the rasmalai") == ["Gulab Jamun"]


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("show me the menu of Dosa Junction 7", "Dosa Junction 7"),
        ("what does dosa junction 7 serve?", "dosa junction 7"),
        ("Dosa Junction 7 ka menu dikhao", "Dosa Junction 7"),
        ("show me the menu under 300", None),
        ("order 2 masala dosa from Dosa Junction 7", None),
    ],
)
def test_a_menu_request_names_the_restaurant(message: str, expected: str | None) -> None:
    assert find_menu_wanted(message) == expected
