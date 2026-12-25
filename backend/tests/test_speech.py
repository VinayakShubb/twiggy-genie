"""Checks what Genie says aloud, which voice is used, and that an interrupted total can't be agreed to."""

import asyncio
import base64
from collections.abc import Awaitable, Callable
from typing import Any

import httpx
import httpx2
import pytest
from langchain_core.messages import AIMessage

from app.agent import run, spoken, spoken_hindi, steps_choose, steps_food, templates
from app.agent.models import AllModelsFailedError
from app.config import get_settings
from app.services import speech
from app.services.voice import Heard
from tests.conftest import CreateToken, build_auth_header
from tests.test_genie_chat import read_turn

pytestmark = pytest.mark.anyio

PREVIEW = {
    "restaurant_name": "Royal Darbar 61",
    "items": [{"name": "Pav Bhaji (Large)", "quantity": 2}, {"name": "Rasmalai (Regular)", "quantity": 1}],
    "total": 352,
    "eta_minutes": 34,
    "warnings": ["It is past the usual hours."],
    "confirm_prompt": "Your order. Shall I place it?",
}
Translate = Callable[[str | None], None]


def ignore_event(name: str, details: dict[str, Any]) -> None:
    """These tests don't look at the events."""


@pytest.fixture
def translate_as(monkeypatch: pytest.MonkeyPatch) -> Translate:
    """Choose what the fake model answers. None means every model is down."""

    def choose(hindi: str | None) -> None:
        async def fake_ask(step: str, messages: Any, tools: Any, read_answer: Any, emit: Any, **_: Any) -> str:
            if hindi is None:
                raise AllModelsFailedError(step)
            try:
                return read_answer(AIMessage("", tool_calls=[{"id": "1", "name": "say_in_hindi", "args": {"hindi": hindi}}]))
            except ValueError as error:
                raise AllModelsFailedError(step) from error

        monkeypatch.setattr(spoken, "ask_models", fake_ask)

    return choose


@pytest.mark.parametrize(
    ("message", "last", "expected"),
    [
        ("Mujhe kuch meetha khana hai, 200 rupay ke andar.", "en", "hi"),
        ("Bhai, ek masala dosa aur do medu vada add kar do.", "en", "hi"),
        ("मुझे भूख लगी है", "en", "hi"),
        ("Something light for dinner please", "hi", "en"),
        ("Do you have two dosas?", "en", "en"),
        # Too short to tell, so the chat stays in its language.
        ("Okay", "hi", "hi"),
        ("Yes.", "en", "en"),
    ],
)
async def test_genie_answers_in_the_language_it_heard(message: str, last: Any, expected: str) -> None:
    assert spoken.find_language(message, last) == expected


async def test_the_total_and_warnings_are_always_said() -> None:
    text = f"Sorry about the rough day. {PREVIEW['confirm_prompt']}"
    words, language = await spoken.build_spoken_reply({"preview": PREVIEW}, text, "en", ignore_event)
    assert language == "en"
    assert words == (
        "Sorry about the rough day. That's 2 Pav Bhaji Large and Rasmalai from Royal Darbar 61. "
        "352 rupees, in about 34 minutes. It is past the usual hours. Shall I place it?"
    )


async def test_the_hindi_total_comes_from_code_even_without_a_model(translate_as: Translate) -> None:
    translate_as(None)
    words, language = await spoken.build_spoken_reply({"preview": PREVIEW}, "Nice pick!", "hi", ignore_event)
    assert language == "hi"
    assert "कुल 352 rupees, करीब 34 minute" in words and "screen" in words and words.endswith("Order कर दूँ?")


async def test_a_translation_that_changes_a_number_is_not_used(translate_as: Translate) -> None:
    text = "That comes to ₹352."
    for wrong in ("ये ₹300 का है।", "Yeh ₹352 ka hai।"):
        translate_as(wrong)
        assert await spoken.build_spoken_reply({}, text, "hi", ignore_event) == (spoken_hindi.LOOK_AT_SCREEN, "hi")
    translate_as("ये ₹352 का है।")
    assert await spoken.build_spoken_reply({}, text, "hi", ignore_event) == ("ये 352 rupees का है।", "hi")


async def test_orders_and_the_second_yes_never_need_a_model(translate_as: Translate) -> None:
    translate_as(None)
    order = {"order": {"status": "PLACED", "restaurant_name": "Royal Darbar 61", "eta_minutes": 34}}
    words, _ = await spoken.build_spoken_reply(order, "Order placed!", "hi", ignore_event)
    assert words == "आपका order हो गया! Royal Darbar 61 जल्दी ही उसे accept करेगा। करीब 34 minute में पहुँच जाएगा।"
    question = templates.build_second_yes_question(2400)
    words, language = await spoken.build_spoken_reply({}, question, "hi", ignore_event)
    assert "2400 rupees" in words and language == "hi"


async def test_choices_are_named_once_with_their_price() -> None:
    cards = {"options": {"dishes": [{"name": "Rasmalai", "price": 124}, {"name": "Gulab Jamun", "price": 148}]}}
    text = "Here are some ideas.\n1. Rasmalai from X, ₹124\n2. Gulab Jamun from X, ₹148\nWhich one would you like?"
    words, _ = await spoken.build_spoken_reply(cards, text, "en", ignore_event)
    assert words == "Here are some ideas. Rasmalai, 124 rupees. Gulab Jamun, 148 rupees. Which one would you like?"


async def test_long_answers_keep_their_question() -> None:
    assert spoken.keep_sentences("One. Two. Three. Four. Five?", 3) == "One. Two. Five?"


@pytest.fixture
def fake_google(monkeypatch: pytest.MonkeyPatch) -> dict[str, int]:
    """A fake Google. Change the status codes to make a voice fail."""
    status = {"texttospeech.googleapis.com": 200, "generativelanguage.googleapis.com": 200}

    def answer(request: httpx2.Request) -> httpx2.Response:
        sound = base64.b64encode(b"\0\0" * 100).decode()
        part = {"inlineData": {"data": sound}}
        body = {"audioContent": "chirp", "candidates": [{"content": {"parts": [part]}}]}
        return httpx2.Response(status[request.url.host], json=body)

    real_client = httpx2.AsyncClient

    def fake_client(**options: Any) -> httpx2.AsyncClient:
        """Only the speaking service gets the fake. Genie's own tool calls bring their own transport."""
        return real_client(**(options or {"transport": httpx2.MockTransport(answer)}))

    monkeypatch.setattr(speech.httpx2, "AsyncClient", fake_client)
    monkeypatch.setattr(get_settings(), "google_tts_api_key", "k")
    monkeypatch.setattr(get_settings(), "google_api_key_1", "g")
    speech.letters_used.clear()
    return status


async def test_the_next_voice_takes_over(fake_google: dict[str, int], monkeypatch: pytest.MonkeyPatch) -> None:
    assert (await speech.make_speech("Hi", "en"))["audio"] == "chirp"
    fake_google["texttospeech.googleapis.com"] = 429
    backup = await speech.make_speech("Hi", "en")
    assert backup["audio_type"] == "audio/wav" and base64.b64decode(backup["audio"]).startswith(b"RIFF")
    fake_google["generativelanguage.googleapis.com"] = 429
    assert await speech.make_speech("Hi", "en") is None
    # Over the daily limit, the paid service isn't asked at all.
    fake_google["texttospeech.googleapis.com"] = fake_google["generativelanguage.googleapis.com"] = 200
    monkeypatch.setattr(speech, "MAX_LETTERS_PER_DAY", 1)
    assert (await speech.make_speech("Hi", "en"))["audio_type"] == "audio/wav"


@pytest.fixture
def speak(client: httpx.AsyncClient, fake_google: dict[str, int], monkeypatch: pytest.MonkeyPatch) -> Callable[..., Awaitable[dict]]:
    """Send a spoken message. Every chat model is down, so Genie uses its simple rules."""

    async def no_model(step: str, *_: Any, **__: Any) -> None:
        raise AllModelsFailedError(step)

    for steps in (steps_food, steps_choose, spoken):
        monkeypatch.setattr(steps, "ask_models", no_model)

    async def send(token: str, message: str, heard_reply: bool = True) -> dict[str, Any]:
        body = {"thread_id": "voice", "message": message, "voice": {"heard_reply": heard_reply}}
        response = await client.post("/api/chat", json=body, headers=build_auth_header(token))
        assert response.status_code == 200, response.text
        return read_turn(response.text)

    return send


async def test_a_yes_counts_only_after_the_total_was_heard(create_token: CreateToken, speak: Callable[..., Awaitable[dict]]) -> None:
    token = await create_token("veg")
    first = await speak(token, "order something spicy under 300")
    assert first["speech"]["audio"] == "chirp"
    assert f"{first['preview']['total']} rupees" in first["speech"]["text"]
    interrupted = await speak(token, "yes", heard_reply=False)
    assert "order" not in interrupted and interrupted["preview"]["total"] == first["preview"]["total"]
    placed = await speak(token, "haan kardo")
    assert placed["order"]["status"] == "PLACED"


async def test_typed_messages_make_no_sound(client: httpx.AsyncClient, create_token: CreateToken) -> None:
    body = {"thread_id": "typed", "message": "yes"}
    response = await client.post("/api/chat", json=body, headers=build_auth_header(await create_token()))
    assert "event: speech" not in response.text


async def test_a_voice_that_hangs_leaves_the_browser_to_speak(
    create_token: CreateToken, speak: Callable[..., Awaitable[dict]], monkeypatch: pytest.MonkeyPatch
) -> None:
    async def hang(text: str, language: str) -> None:
        await asyncio.sleep(60)

    monkeypatch.setattr(run, "make_speech", hang)
    monkeypatch.setattr(run, "MAX_SPEECH_SECONDS", 0.01)
    turn = await speak(await create_token(), "pav bhaji")
    assert turn["speech"]["text"]
    assert "audio" not in turn["speech"]


async def test_translated_hindi_still_gets_a_hindi_answer() -> None:
    # Whisper wrote "Please add one more masala dosa in my cart" for a Hinglish sentence.
    text = "Please add one more masala dosa in my cart."
    assert spoken.find_language(text, "en", "hinglish") == "hi"
    assert spoken.find_language(text, "hi", "en") == "en"
    assert spoken.choose_words_to_show(Heard(text, "hinglish", "Please एक और dosa add कर दो")) == "Please एक और dosa add कर दो"
    assert spoken.choose_words_to_show(Heard("Mujhe kuch accha khilao", "hi", "मुझे कुछ अच्छा खिलाओ")) is None
