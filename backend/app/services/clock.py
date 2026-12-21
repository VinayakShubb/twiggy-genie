"""The current time, in one place so that tests can replace it."""

from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from app.config import get_settings


def get_now() -> datetime:
    """The current time in UTC."""
    return datetime.now(UTC)


def to_local_time(moment: datetime) -> datetime:
    """Convert to Indian time, which opening hours are written in."""
    return moment.astimezone(ZoneInfo(get_settings().tz_name))
