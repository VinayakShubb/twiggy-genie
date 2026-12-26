"""Server-sent events: how the chat and the live order send news to an open page."""

import json
from typing import Any

# Both lines stop the proxies in between from holding events back until the end. The first one does it by
# forbidding compression.
STREAM_HEADERS = {"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"}


def format_event(name: str, details: dict[str, Any]) -> str:
    """Write one event the way browsers expect it."""
    return f"event: {name}\ndata: {json.dumps(details, ensure_ascii=False)}\n\n"
