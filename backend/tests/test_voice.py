"""Checks the keys and the voice rules without calling any AI."""

from types import SimpleNamespace

import httpx
import pytest
from groq import GroqError

from app.agent import models
from app.config import get_settings
from app.errors import TwiggyError
from app.services import voice
from tests.conftest import CreateToken

KEYS = {"groq_api_key": "", "groq_api_key_1": "g1", "groq_api_key_2": "g2", "groq_api_key_3": "g3",
        "google_api_key": "", "google_api_key_1": "a1", "google_api_key_2": "a2"}  # fmt: skip


@pytest.fixture(autouse=True)
def no_google(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test may call Google. The tests about Google switch it on with a fake."""
    monkeypatch.setattr(get_settings(), "google_speech_key", "")


@pytest.fixture
def three_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pretend that all the numbered keys are filled in."""
    for name, value in KEYS.items():
        monkeypatch.setattr(get_settings(), name, value)


def test_every_key_is_a_fallback_and_better_models_come_first(three_keys: None) -> None:
    models.get_models.cache_clear()
    try:
        names = list(models.get_models())
    finally:
        models.get_models.cache_clear()
    settings = get_settings()
    assert names == [
        *(f"{settings.groq_model_primary}#{number}" for number in (1, 2, 3)),
        *(f"{settings.groq_model_secondary}#{number}" for number in (1, 2, 3)),
        *(f"{settings.gemini_model_lite}#{number}" for number in (1, 2)),
        *(f"{settings.gemini_model_flash}#{number}" for number in (1, 2)),
    ]


def test_a_key_without_a_number_still_works(three_keys: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(get_settings(), "groq_api_key", "old")
    monkeypatch.setattr(get_settings(), "groq_api_key_2", "")
    assert get_settings().groq_api_keys == ["old", "g1", "g3"]


@pytest.mark.anyio
async def test_voice_moves_on_to_the_next_key(three_keys: None, monkeypatch: pytest.MonkeyPatch) -> None:
    tried = []

    class FakeGroq:
        def __init__(self, api_key: str, **_: object) -> None:
            self.key = api_key
            self.audio = SimpleNamespace(transcriptions=self)

        async def __aenter__(self) -> "FakeGroq":
            return self

        async def __aexit__(self, *_: object) -> None:
            return None

        async def create(self, **options: object) -> SimpleNamespace:
            if "language" not in options:
                # Checking the language is a second question to the same key.
                return SimpleNamespace(text="दो डोसा दे दो", language="Hindi")
            tried.append(self.key)
            if self.key != "g2":
                raise GroqError("busy")
            return SimpleNamespace(text=" two dosas")

    monkeypatch.setattr(voice, "AsyncGroq", FakeGroq)
    heard = await voice.transcribe(b"sound", "audio/webm;codecs=opus")
    assert (heard.text, heard.language) == ("two dosas", "hi")
    assert tried == ["g1", "g2"]


@pytest.mark.parametrize("invented", ["Altyazı M.K.", " .", ""])
def test_words_invented_for_silence_are_refused(invented: str) -> None:
    # The first three are what Whisper really wrote for a silent recording.
    with pytest.raises(TwiggyError):
        voice.check_words(invented)


@pytest.mark.anyio
async def test_voice_needs_a_login_and_a_short_recording(client: httpx.AsyncClient, create_token: CreateToken) -> None:
    sound = {"Content-Type": "audio/webm"}
    assert (await client.post("/api/voice", content=b"x", headers=sound)).status_code == 401
    headers = {**sound, "Authorization": f"Bearer {await create_token()}"}
    too_long = await client.post("/api/voice", content=b"x" * 1_000_001, headers=headers)
    assert too_long.status_code == 413
    wrong_type = await client.post("/api/voice", content=b"x", headers={**headers, "Content-Type": "text/plain"})
    assert wrong_type.json()["error"]["code"] == "AUDIO_NOT_SUPPORTED"


@pytest.mark.parametrize(
    ("whisper_name", "words", "expected"),
    [
        ("Hindi", "नहीं, इसे हटा दो", "hi"),
        ("Hindi", "Actually मुझे कुछ light चाहिए", "hinglish"),
        ("English", "Order 2 masala dosa please", "en"),
        ("Hindi", "पाव भाजी", None),
    ],
)
def test_the_spoken_language_is_recognised(whisper_name: str, words: str, expected: str | None) -> None:
    assert voice.name_language(whisper_name, words) == expected


@pytest.mark.anyio
@pytest.mark.parametrize("retry_works", [True, False])
async def test_hindi_is_never_shown_in_urdu_letters(retry_works: bool) -> None:
    async def create(language: str | None = None, **_: object) -> SimpleNamespace:
        if language is None:
            return SimpleNamespace(text="ہاں کر دو", language="Urdu")
        if not retry_works:
            raise GroqError("busy")
        return SimpleNamespace(text="हाँ कर दो")

    groq = SimpleNamespace(audio=SimpleNamespace(transcriptions=SimpleNamespace(create=create)))
    heard = await voice.hear_language(groq, "whisper", ("speech.webm", b"sound"))
    assert heard == ("hi", "हाँ कर दो" if retry_works else None)


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("words", "code", "text", "language", "original"),
    [
        ("हां जी कर दो ऑर्डर", "hi", "haan ji kar do order", "hi", "हां जी कर दो ऑर्डर"),
        ("actually mujhe kuch light chahie", "hi-Latn", "actually mujhe kuch light chahie", "hinglish", None),
        ("maine bola na order place kar do", "en", "maine bola na order place kar do", "hinglish", None),
        ("show me pav bhaji", "en", "show me pav bhaji", "en", None),
    ],
)
async def test_google_hears_first(
    monkeypatch: pytest.MonkeyPatch, words: str, code: str, text: str, language: str, original: str | None
) -> None:
    async def ask_chirp(audio: bytes, languages: list[str]) -> tuple[str, str]:
        return words, code

    monkeypatch.setattr(get_settings(), "google_speech_key", "key")
    monkeypatch.setattr(voice, "ask_chirp", ask_chirp)
    assert await voice.transcribe(b"sound", "audio/webm") == voice.Heard(text, language, original)


@pytest.mark.anyio
async def test_groq_takes_over_when_google_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    async def hear_with_groq(audio: bytes, ending: str) -> voice.Heard:
        return voice.Heard("two dosas")

    # A broken key must not stop the voice either.
    monkeypatch.setattr(get_settings(), "google_speech_key", "{broken")
    monkeypatch.setattr(voice, "hear_with_groq", hear_with_groq)
    assert (await voice.transcribe(b"sound", "audio/webm")).text == "two dosas"
