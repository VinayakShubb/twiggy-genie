"""All settings, read from environment variables or backend/.env."""

from functools import lru_cache
from pathlib import Path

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

    @property
    def app_database_url(self) -> str:
        """Pooled link, used by the running app."""
        return use_psycopg_driver(self.database_url)

    @property
    def migration_database_url(self) -> str:
        """Direct link, used by migrations, which need a normal unpooled connection."""
        return use_psycopg_driver(self.database_url_direct)

    @property
    def allowed_origin_list(self) -> list[str]:
        """Websites whose browser code may call this API."""
        return split_by_comma(self.allowed_origins)

    @property
    def allowed_host_list(self) -> list[str]:
        """Host names the MCP server answers to, each with and without a port."""
        hosts = split_by_comma(self.allowed_hosts)
        return hosts + [f"{host}:*" for host in hosts]


@lru_cache
def get_settings() -> Settings:
    """Read the settings once and reuse them."""
    return Settings()
