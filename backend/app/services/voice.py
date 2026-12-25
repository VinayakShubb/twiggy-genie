"""Turns a short recording into text with Groq's Whisper model.

The text then goes through the same chat as typed words, so voice can't skip any rule or any yes.
"""

import logging
from itertools import product

from groq import AsyncGroq, GroqError

from app.config import get_settings
from app.errors import TwiggyError

logger = logging.getLogger(__name__)

# About one minute of speech. Vercel and Render accept this size easily.
MAX_AUDIO_BYTES = 1_000_000
# Groq usually needs half a second. When it stalls, the next key is faster than waiting.
VOICE_TIMEOUT_SECONDS = 5
# A little less exact with Hindi, but it has its own daily limit.
BACKUP_MODEL = "whisper-large-v3-turbo"
# Whisper invents these for silence. It also invents "thank you", but people say that to end the chat.
# Groq's own silence score is always 0, so it can't be used.
INVENTED_FOR_SILENCE = {"thanks for watching", "you"}
FILE_ENDINGS = {"audio/webm": "webm", "audio/mp4": "mp4", "audio/ogg": "ogg", "audio/wav": "wav", "audio/mpeg": "mp3"}
# Names that Whisper would otherwise spell in its own way.
SPELLING_HINT = "Food order in India: masala dosa, pav bhaji, medu vada, rasmalai, dabeli, paneer, biryani, kathi roll."


async def transcribe(audio: bytes, content_type: str) -> str:
    """Return what was said, in English letters. Each Groq key is tried, first with the better model."""
    ending = FILE_ENDINGS.get(content_type.partition(";")[0].strip().lower())
    if ending is None:
        raise TwiggyError("AUDIO_NOT_SUPPORTED", "This browser's recording format isn't supported. Please type instead.")
    if not audio or len(audio) > MAX_AUDIO_BYTES:
        raise TwiggyError("AUDIO_SIZE", "That recording was empty or too long. Please try a shorter one.")

    settings = get_settings()
    models = dict.fromkeys([settings.groq_model_voice, BACKUP_MODEL])
    for model, (number, key) in product(models, enumerate(settings.groq_api_keys, start=1)):
        try:
            async with AsyncGroq(api_key=key, max_retries=0, timeout=VOICE_TIMEOUT_SECONDS) as groq:
                result = await groq.audio.transcriptions.create(
                    model=model,
                    file=(f"speech.{ending}", audio),
                    # Hindi and Hinglish then also come back in English letters, which the rest of Genie expects.
                    language="en",
                    prompt=SPELLING_HINT,
                    temperature=0,
                )
        except GroqError as error:
            logger.warning("Hearing failed with %s and Groq key %s: %s", model, number, type(error).__name__)
            continue
        return check_words(result.text.replace("’", "'"))
    raise TwiggyError("VOICE_BUSY", "Voice is busy right now. Please type your message.", 503)


def check_words(text: str) -> str:
    """Refuse what Whisper writes when nobody spoke. The website also measures the loudness before sending."""
    text = text.strip()
    words = text.lower().strip(" .!?")
    if not words or not text.isascii() or words in INVENTED_FOR_SILENCE:
        raise TwiggyError("NOTHING_HEARD", "I didn't catch that. Please try again.", 422)
    return text
