"""Turns Genie's words into sound.

Google Cloud's Chirp voice comes first. Gemini has a voice with the same name, so it is the backup. If both fail, the
browser reads the words with its own voice, so Genie is never silent.
"""

import base64
import io
import logging
import wave
from typing import Any, Literal

import httpx2

from app.config import get_settings
from app.services import clock

logger = logging.getLogger(__name__)

Language = Literal["en", "hi"]

CHIRP_URL = "https://texttospeech.googleapis.com/v1/text:synthesize"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
LOCALES: dict[Language, str] = {"en": "en-IN", "hi": "hi-IN"}
# A little faster than normal sounds more like a person talking.
SPEAKING_RATE = 1.05
CHIRP_TIMEOUT_SECONDS = 6
GEMINI_TIMEOUT_SECONDS = 10
GEMINI_SAMPLES_PER_SECOND = 24_000
# Google gives a million free letters a month. Stopping at this many a day keeps us inside that.
MAX_LETTERS_PER_DAY = 32_000
letters_used: dict[str, int] = {}


async def make_speech(text: str, language: Language) -> dict[str, str] | None:
    """Return the sound as {"audio": base64, "audio_type": ...}, or None when no voice is available."""
    settings = get_settings()
    async with httpx2.AsyncClient() as http:
        if settings.google_tts_api_key and has_letters_left(text):
            try:
                return await ask_chirp(http, settings.google_tts_api_key.strip(), text, language)
            except (httpx2.HTTPError, KeyError) as error:
                log_failure("Chirp", error)
        for key in settings.google_api_keys:
            try:
                return await ask_gemini(http, key, text)
            except (httpx2.HTTPError, KeyError, IndexError) as error:
                log_failure("Gemini", error)
    return None


def has_letters_left(text: str) -> bool:
    """Count today's letters, and say whether this text still fits. A restart starts the count again."""
    today = clock.get_now().date().isoformat()
    used = letters_used.get(today, 0) + len(text)
    if used > MAX_LETTERS_PER_DAY:
        return False
    letters_used.clear()
    letters_used[today] = used
    return True


def log_failure(voice: str, error: Exception) -> None:
    """Write down what went wrong. Only the status, because an error text could hold more than we want in a log."""
    status = error.response.status_code if isinstance(error, httpx2.HTTPStatusError) else ""
    logger.warning("The %s voice failed: %s %s", voice, type(error).__name__, status)


async def ask_chirp(http: httpx2.AsyncClient, key: str, text: str, language: Language) -> dict[str, str]:
    """Google Cloud Text-to-Speech. It answers with an MP3."""
    locale = LOCALES[language]
    body = {
        "input": {"text": text},
        "voice": {"languageCode": locale, "name": f"{locale}-Chirp3-HD-{get_settings().genie_voice}"},
        "audioConfig": {"audioEncoding": "MP3", "speakingRate": SPEAKING_RATE},
    }
    answer = await post(http, CHIRP_URL, key, body, CHIRP_TIMEOUT_SECONDS)
    return {"audio": answer["audioContent"], "audio_type": "audio/mpeg"}


async def ask_gemini(http: httpx2.AsyncClient, key: str, text: str) -> dict[str, str]:
    """Gemini's voice. It hears the language by itself and usually answers with bare sound, without a file header."""
    settings = get_settings()
    voice = {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": settings.genie_voice}}}
    body = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": voice},
    }
    answer = await post(http, GEMINI_URL.format(model=settings.gemini_model_voice), key, body, GEMINI_TIMEOUT_SECONDS)
    sound = base64.b64decode(answer["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    if not sound.startswith(b"RIFF"):
        sound = add_wav_header(sound)
    return {"audio": base64.b64encode(sound).decode(), "audio_type": "audio/wav"}


async def post(http: httpx2.AsyncClient, url: str, key: str, body: dict[str, Any], timeout: int) -> dict[str, Any]:
    """Send one request. The key goes in a header, because web addresses end up in logs."""
    response = await http.post(url, headers={"x-goog-api-key": key}, json=body, timeout=timeout)
    response.raise_for_status()
    return response.json()


def add_wav_header(sound: bytes) -> bytes:
    """Browsers can only play bare sound after a header says how fast it runs."""
    file = io.BytesIO()
    with wave.open(file, "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(GEMINI_SAMPLES_PER_SECOND)
        writer.writeframes(sound)
    return file.getvalue()
