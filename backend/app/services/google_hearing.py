"""Turns a recording into text with Google Cloud's Chirp model. It hears Hindi and Hinglish best."""

import asyncio
import base64
import json
from functools import lru_cache

import httpx2
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2 import service_account

from app.config import get_settings

# Chirp 2 in Singapore, next to our server. Google doesn't offer Chirp 3 there.
REGION = "asia-southeast1"
MODEL = "chirp_2"
SCOPE = "https://www.googleapis.com/auth/cloud-platform"
TIMEOUT_SECONDS = 6
# Without this list "okay, place it" was heard as "okay please set". The boost is a gentle push, from 0 to 20.
EXPECTED_PHRASES = [
    "place it", "okay place it", "yes place it", "place the order", "order it", "yes", "something else", "dessert", "Rasmalai",
    "Gulab Jamun", "Fruit Custard", "Pani Puri", "Pav Bhaji", "Dabeli", "Medu Vada", "Masala Dosa", "Mysore Masala Dosa",
    "Biryani", "Paneer", "Kathi Roll", "Schezwan Fried Rice",
]  # fmt: skip
PHRASE_BOOST = 10


class GoogleHearingError(Exception):
    """Google could not answer, so the backup should."""


@lru_cache
def get_credentials(key_file: str) -> service_account.Credentials:
    """Read the key file from the settings. Kept, because a login is valid for an hour."""
    # Quotes are needed around the file in .env, and are easily pasted into Render too. So only { to } is read.
    content = key_file[key_file.find("{") : key_file.rfind("}") + 1]
    return service_account.Credentials.from_service_account_info(json.loads(content, strict=False), scopes=[SCOPE])


async def ask_chirp(audio: bytes, languages: list[str]) -> tuple[str, str]:
    """Return the words and the language code, such as "hi". The words are empty if nobody spoke."""
    try:
        credentials = get_credentials(get_settings().google_speech_key)
        if not credentials.valid:
            # Logging in is not async, so it gets its own thread.
            await asyncio.to_thread(credentials.refresh, Request())
        project = credentials.project_id
        url = f"https://{REGION}-speech.googleapis.com/v2/projects/{project}/locations/{REGION}/recognizers/_:recognize"
        phrases = [{"value": phrase, "boost": PHRASE_BOOST} for phrase in EXPECTED_PHRASES]
        body = {
            "config": {
                "autoDecodingConfig": {},
                "languageCodes": languages,
                "model": MODEL,
                "adaptation": {"phraseSets": [{"inlinePhraseSet": {"phrases": phrases}}]},
            },
            "content": base64.b64encode(audio).decode(),
        }
        async with httpx2.AsyncClient(timeout=TIMEOUT_SECONDS) as http:
            response = await http.post(url, headers={"Authorization": f"Bearer {credentials.token}"}, json=body)
            response.raise_for_status()
        results = response.json().get("results", [])
    except httpx2.HTTPStatusError as error:
        raise GoogleHearingError(f"status {error.response.status_code}") from error
    except (httpx2.HTTPError, GoogleAuthError, ValueError) as error:
        # Only the type, because the text could hold a part of the key.
        raise GoogleHearingError(type(error).__name__) from None
    parts = [result["alternatives"][0].get("transcript", "") for result in results if result.get("alternatives")]
    language = next((result["languageCode"] for result in results if result.get("languageCode")), "")
    return " ".join(part.strip() for part in parts).strip(), language
