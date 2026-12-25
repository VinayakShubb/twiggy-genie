"""Turns a short recording into text. Google's Chirp comes first, and Whisper on Groq is the backup.

The text then goes through the same chat as typed words, so voice can't skip any rule or any yes.
"""

import asyncio
import logging
import re
from dataclasses import dataclass
from itertools import product
from typing import Literal

from groq import AsyncGroq, GroqError, RateLimitError

from app.config import get_settings
from app.errors import TwiggyError
from app.services.google_hearing import GoogleHearingError, ask_chirp
from app.services.hindi_letters import has_hindi_letters, is_hindi_in_english_letters, write_in_english_letters

logger = logging.getLogger(__name__)

# About one minute of speech. Vercel and Render accept this size easily.
MAX_AUDIO_BYTES = 1_000_000
# Groq usually needs half a second. When it stalls, the next key is faster than waiting.
VOICE_TIMEOUT_SECONDS = 5
LANGUAGE_TIMEOUT_SECONDS = 3
# A little less exact with Hindi, but it has its own daily limit.
BACKUP_MODEL = "whisper-large-v3-turbo"
# Whisper invents these for silence. It also invents "thank you", but people say that to end the chat.
# Groq's own silence score is always 0, so it can't be used.
INVENTED_FOR_SILENCE = {"thanks for watching", "you"}
FILE_ENDINGS = {"audio/webm": "webm", "audio/mp4": "mp4", "audio/ogg": "ogg", "audio/wav": "wav", "audio/mpeg": "mp3"}
# Names that Whisper would otherwise spell in its own way.
SPELLING_HINT = "Food order in India: masala dosa, mysore masala dosa, pani puri, pav bhaji, medu vada, rasmalai, dabeli, paneer, biryani, kathi roll."


SpokenLanguage = Literal["en", "hi", "hinglish"]
# Whisper may take spoken Hindi for one of these, because they sound alike. Urdu even has other letters.
SOUNDS_LIKE_HINDI = {"urdu", "punjabi", "marathi", "nepali"}
# "Haan" or "pav bhaji" is too short to tell a language from.
SHORT_SPEECH_WORDS = 2
# Letters after the Latin ones, such as Urdu, Tamil or Bengali.
OTHER_LETTERS = re.compile(r"[\u0590-\u1cff]")


@dataclass
class Heard:
    """What the user said. The text is in English letters, because the rest of Genie reads those."""

    text: str
    # None if it was too short to tell, or if the check failed.
    language: SpokenLanguage | None = None
    # The same words in the user's own language.
    original: str | None = None


async def transcribe(audio: bytes, content_type: str) -> Heard:
    """Return what was said and in which language."""
    ending = FILE_ENDINGS.get(content_type.partition(";")[0].strip().lower())
    if ending is None:
        raise TwiggyError("AUDIO_NOT_SUPPORTED", "This browser's recording format isn't supported. Please type instead.")
    if not audio or len(audio) > MAX_AUDIO_BYTES:
        raise TwiggyError("AUDIO_SIZE", "That recording was empty or too long. Please try a shorter one.")

    if get_settings().google_speech_key:
        try:
            return await hear_with_google(audio)
        except GoogleHearingError as error:
            logger.warning("Hearing failed with Google, so Groq is next: %s", error)
    else:
        logger.warning("Hearing uses Groq, because GOOGLE_SPEECH_KEY is empty")
    return await hear_with_groq(audio, ending)


async def hear_with_google(audio: bytes) -> Heard:
    """Chirp writes Hindi in Hindi letters. The rest of Genie gets it in English letters, and the original too."""
    words, language = await ask_chirp(audio, ["auto"])
    if OTHER_LETTERS.search(words) and not has_hindi_letters(words):
        # Hindi taken for a language with other letters, such as Urdu.
        words, language = await ask_chirp(audio, ["hi-IN"])
    text = check_words(write_in_english_letters(words).replace("₹", "Rs "))
    if has_hindi_letters(words):
        return Heard(text, name_language("hindi", words), words)
    is_hinglish = language.lower().startswith("hi") or is_hindi_in_english_letters(words)
    return Heard(text, "hinglish" if is_hinglish else name_language("english", words))


async def hear_with_groq(audio: bytes, ending: str) -> Heard:
    """Try each Groq key, first with the better model."""
    settings = get_settings()
    models = dict.fromkeys([settings.groq_model_voice, BACKUP_MODEL])
    for model, (number, key) in product(models, enumerate(settings.groq_api_keys, start=1)):
        try:
            async with AsyncGroq(api_key=key, max_retries=0, timeout=VOICE_TIMEOUT_SECONDS) as groq:
                file = (f"speech.{ending}", audio)
                result, (language, original) = await asyncio.gather(
                    # Hindi and Hinglish then also come back in English letters. Some of it even comes back translated,
                    # so the language is checked separately, at the same time.
                    groq.audio.transcriptions.create(
                        model=model, file=file, language="en", prompt=SPELLING_HINT, temperature=0
                    ),
                    hear_language(groq, model, file),
                )
        except GroqError as error:
            logger.warning("Hearing failed with %s and Groq key %s: %s", model, number, type(error).__name__)
            continue
        return Heard(check_words(result.text.replace("’", "'")), language, original)
    raise TwiggyError("VOICE_BUSY", "Voice is busy right now. Please type your message.", 503)


async def hear_language(groq: AsyncGroq, model: str, file: tuple[str, bytes]) -> tuple[SpokenLanguage | None, str | None]:
    """The language that was spoken, and the words in it. This is only a help, so a failure stops nothing."""
    options = {"model": model, "file": file, "temperature": 0, "timeout": LANGUAGE_TIMEOUT_SECONDS}
    try:
        result = await groq.audio.transcriptions.create(response_format="verbose_json", **options)
        if result.language.lower() not in SOUNDS_LIKE_HINDI:
            return name_language(result.language, result.text), result.text.strip()
    except GroqError as error:
        if isinstance(error, RateLimitError) and model != BACKUP_MODEL:
            return await hear_language(groq, BACKUP_MODEL, file)
        return None, None
    try:
        # Ask once more for Hindi, so that the chat shows Hindi letters.
        result = await groq.audio.transcriptions.create(language="hi", **options)
    except GroqError:
        return "hi", None
    return name_language("hindi", result.text), result.text.strip()


def name_language(whisper_name: str, words: str) -> SpokenLanguage | None:
    """Whisper writes Hindi in its own letters and leaves English words in English ones. A mix is Hinglish."""
    if len(words.split()) <= SHORT_SPEECH_WORDS:
        return None
    if whisper_name.lower() != "hindi":
        return "en"
    return "hinglish" if re.search(r"[a-zA-Z]", words) else "hi"


def check_words(text: str) -> str:
    """Refuse what Whisper writes when nobody spoke. The website also measures the loudness before sending."""
    text = text.strip()
    words = text.lower().strip(" .!?")
    if not words or not text.isascii() or words in INVENTED_FOR_SILENCE:
        raise TwiggyError("NOTHING_HEARD", "I didn't catch that. Please try again.", 422)
    return text
