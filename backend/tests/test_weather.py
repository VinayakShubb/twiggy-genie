"""Checks the weather: what counts as rain or heat, how often we ask, and that a failure changes nothing."""

import httpx
import httpx2
import pytest

from app.schemas import WeatherResponse
from app.services import weather
from app.services.locations import CITY_CENTRES
from tests.conftest import CreateToken, build_auth_header

pytestmark = pytest.mark.anyio

real_ask_weather_service = weather.ask_weather_service


@pytest.mark.parametrize(
    ("temperature", "sky_code", "kind"),
    [(24, 63, "rainy"), (36, 95, "rainy"), (32, 0, "hot"), (20.4, 1, "cool"), (25, 3, "pleasant"), (25, 45, "pleasant")],
)
def test_the_weather_becomes_one_word(temperature: float, sky_code: int, kind: str) -> None:
    assert weather.describe_weather("Pune", temperature, sky_code).kind == kind


class FakeService:
    """Counts how often it is asked, and can be switched off."""

    def __init__(self) -> None:
        self.calls = 0
        self.is_down = False

    async def ask(self) -> dict[str, WeatherResponse]:
        """Answer or fail."""
        self.calls += 1
        if self.is_down:
            raise httpx2.ConnectError("The service is down.")
        return {city: WeatherResponse(city=city, kind="rainy", temperature=24) for city in CITY_CENTRES}


async def test_it_updates_every_30_minutes_and_retries_after_5(monkeypatch: pytest.MonkeyPatch) -> None:
    service = FakeService()
    monkeypatch.setattr(weather, "ask_weather_service", service.ask)

    def pass_minutes(minutes: int) -> None:
        weather.saved.next_update_at -= minutes * 60

    assert (await weather.get_weather("Mumbai")).kind == "rainy"
    pass_minutes(29)
    await weather.get_weather("Pune")
    assert weather.get_saved_weather("Pune") is not None
    assert service.calls == 1

    pass_minutes(2)
    assert weather.get_saved_weather("Pune") is None
    service.is_down = True
    assert await weather.get_weather("Mumbai") is None
    pass_minutes(4)
    assert await weather.get_weather("Mumbai") is None
    assert service.calls == 2

    pass_minutes(2)
    service.is_down = False
    assert await weather.get_weather("Mumbai") is not None
    assert service.calls == 3


async def test_each_city_gets_its_own_weather(monkeypatch: pytest.MonkeyPatch) -> None:
    def answer(request: httpx2.Request) -> httpx2.Response:
        assert len(request.url.params["latitude"].split(",")) == len(CITY_CENTRES)
        return httpx2.Response(200, json=[{"current": {"temperature_2m": 30 + place, "weather_code": 0}} for place in range(6)])

    client = httpx2.AsyncClient
    monkeypatch.setattr(weather.httpx2, "AsyncClient", lambda: client(transport=httpx2.MockTransport(answer)))
    found = await real_ask_weather_service()
    assert [found[city].temperature for city in CITY_CENTRES] == [30, 31, 32, 33, 34, 35]


async def test_users_get_the_weather_of_their_city(
    client: httpx.AsyncClient, create_token: CreateToken, monkeypatch: pytest.MonkeyPatch
) -> None:
    headers = build_auth_header(await create_token(city="Chennai"))
    assert (await client.get("/api/me/weather", headers=headers)).json() is None
    monkeypatch.setattr(weather, "ask_weather_service", FakeService().ask)
    monkeypatch.setattr(weather, "saved", weather.SavedWeather())
    assert (await client.get("/api/me/weather", headers=headers)).json() == {"city": "Chennai", "kind": "rainy", "temperature": 24}
    assert (await client.get("/api/me/weather")).status_code == 401
