"""All settings, read from environment variables or backend/.env."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_FOLDER = Path(__file__).resolve().parent.parent
DATA_FOLDER = BACKEND_FOLDER.parent / "data"


def use_psycopg_driver(database_url: str) -> str:
    """Neon gives postgresql:// links. SQLAlchemy needs the driver named in the link too."""
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    return database_url


def split_by_comma(text: str) -> list[str]:
    """Turn "a, b" into ["a", "b"]."""
    return [part.strip() for part in text.split(",") if part.strip()]


def keep_filled(keys: list[str]) -> list[str]:
    """Drop empty and repeated keys, and keep the order."""
    return list(dict.fromkeys(key.strip() for key in keys if key.strip()))


class Settings(BaseSettings):
    """One typed place for every setting, so a missing one fails at startup and not mid-order."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_FOLDER / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        # Without this, a settings error would print the secret value into the logs.
        hide_input_in_errors=True,
    )

    database_url: str
    database_url_direct: str
    jwt_secret: str = Field(min_length=32)
    jwt_expires_minutes: int = 10080

    public_base_url: str = "http://localhost:8000"
    allowed_hosts: str = "localhost,127.0.0.1"
    allowed_origins: str = "http://localhost:3000"

    delivery_speed_kmh: float = Field(default=25, gt=0)
    high_value_threshold: int = 2000
    confirmation_ttl_seconds: int = 300
    # 1.0 means real minutes. 0.1 makes an order move ten times faster, for demos.
    sim_speed: float = Field(default=1.0, gt=0)
    # False: outside opening hours an order gets a warning. True: it is refused.
    enforce_open_hours: bool = False
    tz_name: str = "Asia/Kolkata"

    # "chain" tries the online models in order. "ollama" uses a model on your own computer.
    llm_provider: Literal["chain", "ollama"] = "chain"
    # The keys are tried in order. A setting without a number also works, and empty ones are skipped.
    groq_api_key: str = ""
    groq_api_key_1: str = ""
    groq_api_key_2: str = ""
    groq_api_key_3: str = ""
    # The whole key file of a Google service account that may only use Speech-to-Text.
    google_speech_key: str = ""
    groq_model_voice: str = "whisper-large-v3"
    groq_model_primary: str = "openai/gpt-oss-120b"
    groq_model_secondary: str = "qwen/qwen3.8-27b"
    google_api_key: str = ""
    google_api_key_1: str = ""
    google_api_key_2: str = ""
    gemini_model_lite: str = "gemini-3.5-flash-lite"
    gemini_model_flash: str = "gemini-3.8-flash"
    # Google Cloud Text-to-Speech, for the voice Genie speaks with.
    google_tts_api_key: str = ""
    # Gemini has the same voice under the same name, for when Google Cloud fails.
    genie_voice: str = "Despina"
    gemini_model_voice: str = "gemini-3.8-flash-lite-tts"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3:8b"
    # The port this server runs on. Render sets it.
    port: int = 8000

    @property
    def app_database_url(self) -> str:
        """Pooled link, used by the running app."""
        return use_psycopg_driver(self.database_url)

    @property
    def migration_database_url(self) -> str:
        """Direct link, used by migrations, which need a normal unpooled connection."""
        return use_psycopg_driver(self.database_url_direct)

    @property
    def groq_api_keys(self) -> list[str]:
        """Every Groq key we have, first choice first. Chat and voice share them."""
        return keep_filled([self.groq_api_key, self.groq_api_key_1, self.groq_api_key_2, self.groq_api_key_3])

    @property
    def google_api_keys(self) -> list[str]:
        """Every Gemini key we have, first choice first."""
        return keep_filled([self.google_api_key, self.google_api_key_1, self.google_api_key_2])

    @property
    def allowed_origin_list(self) -> list[str]:
        """Websites whose browser code may call this API."""
        return split_by_comma(self.allowed_origins)

    @property
    def allowed_host_list(self) -> list[str]:
        """Host names the MCP server answers to, each with and without a port."""
        # Genie calls this server from the same machine, so that address is always allowed.
        hosts = {*split_by_comma(self.allowed_hosts), "127.0.0.1"}
        return [*hosts, *(f"{host}:*" for host in hosts)]

    @property
    def own_mcp_url(self) -> str:
        """Our MCP server, reached without going out to the internet."""
        return f"http://127.0.0.1:{self.port}/mcp"


@lru_cache
def get_settings() -> Settings:
    """Read the settings once and reuse them."""
    return Settings()
