"""Shared test setup.

Tests use a temporary schema with a random name in the real Postgres database. It gets its own
tables and catalogue and is deleted at the end, so tests never touch real users or orders.
"""

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator
from contextlib import asynccontextmanager
from uuid import uuid4

import httpx
import httpx2
import pytest
from langgraph.checkpoint.memory import InMemorySaver
from sqlalchemy import create_engine, text

import app.main as main_module
from app import db
from app.agent import mcp_client
from app.api.eval import recent_calls
from app.config import get_settings
from app.main import app
from app.models import Base
from app.seed import seed_catalogue
from app.services import weather

CreateToken = Callable[..., Awaitable[str]]


@pytest.fixture(scope="session")
def anyio_backend() -> tuple[str, dict]:
    """Run async tests on asyncio. The Postgres driver can't use the default Windows event loop."""
    return "asyncio", {"loop_factory": asyncio.SelectorEventLoop}


@pytest.fixture(autouse=True)
def no_real_weather(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tests never ask the real weather service, and every test starts with nothing saved."""

    async def fail() -> dict:
        raise TimeoutError

    monkeypatch.setattr(weather, "ask_weather_service", fail)
    monkeypatch.setattr(weather, "saved", weather.SavedWeather())


@pytest.fixture(scope="session")
def test_schema() -> Iterator[str]:
    """Create a temporary schema with tables and the full catalogue, then delete it."""
    schema_name = f"test_{uuid4().hex}"
    engine = create_engine(get_settings().migration_database_url)
    test_engine = engine.execution_options(schema_translate_map={None: schema_name})
    with engine.begin() as connection:
        connection.execute(text(f"CREATE SCHEMA {schema_name}"))
    try:
        with test_engine.begin() as connection:
            Base.metadata.create_all(connection)
            seed_catalogue(connection)
        yield schema_name
    finally:
        with engine.begin() as connection:
            connection.execute(text(f"DROP SCHEMA {schema_name} CASCADE"))
        engine.dispose()


@pytest.fixture(scope="session")
async def client(test_schema: str, anyio_backend: tuple) -> AsyncIterator[httpx.AsyncClient]:
    """A client that calls our app directly, with every query sent to the temporary schema."""

    @asynccontextmanager
    async def open_temporary_memory() -> AsyncIterator[InMemorySaver]:
        """Test chats are kept in memory only."""
        yield InMemorySaver()

    def create_direct_client(token: str) -> httpx2.AsyncClient:
        """Genie's tool calls reach our app without a running server."""
        return httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), headers=build_auth_header(token))

    main_module.open_chat_memory = open_temporary_memory
    mcp_client.create_http_client = create_direct_client
    engine = db.create_database_engine(get_settings().app_database_url)
    db.open_session.configure(bind=engine.execution_options(schema_translate_map={None: test_schema}))
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8000") as http_client,
    ):
        yield http_client
    await engine.dispose()


@pytest.fixture(scope="session")
def create_token(client: httpx.AsyncClient) -> CreateToken:
    """A helper that makes a test user and returns their token."""

    async def create(diet: str = "veg", allergens: list[str] | None = None, city: str = "Bengaluru") -> str:
        body = {"diet": diet, "allergens": allergens or [], "city": city, "budget": 500}
        response = await client.post("/api/eval/token", json=body)
        assert response.status_code == 200, response.text
        return response.json()["token"]

    return create


def build_auth_header(token: str) -> dict[str, str]:
    """The header that logs a request in."""
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(autouse=True)
def reset_rate_limit() -> None:
    """Tests make test users quickly, so each one starts with a fresh limit."""
    recent_calls.clear()
