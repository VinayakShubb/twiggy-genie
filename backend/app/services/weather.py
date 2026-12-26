"""The weather in our cities, from the free Open-Meteo service. It is a nice extra, so Genie never waits for it.

One request covers every city. The answer is kept for 30 minutes, so many users cause no extra requests.
Only the city centres are sent, never a user's address.
"""

import asyncio
import logging
import time
from dataclasses import dataclass, field

import httpx2

from app.schemas import WeatherResponse
from app.services.locations import CITY_CENTRES

logger = logging.getLogger(__name__)

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
MAX_WAIT_SECONDS = 5
SECONDS_BETWEEN_UPDATES = 30 * 60
# After a failure, try again sooner.
SECONDS_BEFORE_RETRY = 5 * 60

HOT_FROM = 32
COOL_UP_TO = 20
# The service describes the sky with numbers. These mean drizzle, rain, showers and thunderstorms.
RAIN_CODES = {*range(51, 68), *range(80, 83), *range(95, 100)}


@dataclass
class SavedWeather:
    """The last answer, and when to ask again."""

    cities: dict[str, WeatherResponse] = field(default_factory=dict)
    next_update_at: float = 0


saved = SavedWeather()
# Two users at the same moment should cause one request, not two.
update_lock = asyncio.Lock()


def describe_weather(city: str, temperature: float, sky_code: int) -> WeatherResponse:
    """Turn the numbers into the one word that matters for food."""
    degrees = round(temperature)
    kind = "rainy" if sky_code in RAIN_CODES else "hot" if degrees >= HOT_FROM else "cool" if degrees <= COOL_UP_TO else "pleasant"
    return WeatherResponse(city=city, kind=kind, temperature=degrees)


async def ask_weather_service() -> dict[str, WeatherResponse]:
    """Ask for all cities at once. The answers come back in the same order."""
    places = {
        "latitude": ",".join(str(centre.lat) for centre in CITY_CENTRES.values()),
        "longitude": ",".join(str(centre.lng) for centre in CITY_CENTRES.values()),
        "current": "temperature_2m,weather_code",
    }
    async with asyncio.timeout(MAX_WAIT_SECONDS), httpx2.AsyncClient() as http:
        response = await http.get(WEATHER_URL, params=places)
    response.raise_for_status()
    answers = [answer["current"] for answer in response.json()]
    return {
        city: describe_weather(city, now["temperature_2m"], now["weather_code"])
        for city, now in zip(CITY_CENTRES, answers, strict=True)
    }


def get_saved_weather(city: str) -> WeatherResponse | None:
    """The weather the home screen already asked for. Genie uses this one, because its answers must stay fast."""
    return saved.cities.get(city) if time.monotonic() < saved.next_update_at else None


async def get_weather(city: str) -> WeatherResponse | None:
    """The weather in one city, at most 30 minutes old. None if the service has no answer right now."""
    async with update_lock:
        if time.monotonic() >= saved.next_update_at:
            try:
                saved.cities = await ask_weather_service()
                saved.next_update_at = time.monotonic() + SECONDS_BETWEEN_UPDATES
            except (httpx2.HTTPError, TimeoutError, KeyError, TypeError, ValueError) as error:
                # Old weather could be wrong, so it is dropped. The app works as before without it.
                logger.warning("No weather right now: %s", type(error).__name__)
                saved.cities = {}
                saved.next_update_at = time.monotonic() + SECONDS_BEFORE_RETRY
    return saved.cities.get(city)
