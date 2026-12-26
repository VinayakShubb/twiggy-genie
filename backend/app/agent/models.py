"""The AI models, in order of preference. If one is busy, the next one answers."""

import asyncio
import logging
import re
import time
from collections.abc import Callable, Sequence
from functools import lru_cache
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama

from app.config import get_settings

logger = logging.getLogger(__name__)

# Google refuses a time limit below 10 seconds.
MODEL_TIMEOUT_SECONDS = 10
# A good answer takes one or two seconds. After this long, the next model is asked.
MAX_MODEL_SECONDS = 6
# All models together get this long for one step. Then the simple rules answer, so the user never waits forever.
MAX_STEP_SECONDS = 12
# After a model is over its limit or overloaded, don't ask it again for this long. Each time in a row doubles it,
# because a model that used up its limit for the day would otherwise slow down one answer every minute.
REST_SECONDS = 60
MAX_REST_SECONDS = 15 * 60
resting_until: dict[str, float] = {}
failures_in_a_row: dict[str, int] = {}

EmitEvent = Callable[[str, dict[str, Any]], None]


class AllModelsFailedError(Exception):
    """No model gave a usable answer. Genie then falls back to simple rules."""


@lru_cache
def get_models() -> dict[str, BaseChatModel]:
    """Every model with every key, best first. The names look like "model#1", where 1 is the number of the key.

    A better model with another key comes before a weaker model.
    max_retries is low because waiting for a busy model is slower than asking the next one.
    """
    settings = get_settings()
    if settings.llm_provider == "ollama":
        return {settings.ollama_model: ChatOllama(model=settings.ollama_model, base_url=settings.ollama_base_url, temperature=0)}
    models: dict[str, BaseChatModel] = {}
    for name in (settings.groq_model_primary, settings.groq_model_secondary):
        for number, key in enumerate(settings.groq_api_keys, start=1):
            models[f"{name}#{number}"] = ChatGroq(
                model=name, api_key=key, temperature=0, max_retries=0, timeout=MODEL_TIMEOUT_SECONDS
            )
    for name in (settings.gemini_model_lite, settings.gemini_model_flash):
        for number, key in enumerate(settings.google_api_keys, start=1):
            models[f"{name}#{number}"] = ChatGoogleGenerativeAI(
                model=name,
                google_api_key=key,
                temperature=0,
                max_retries=1,
                timeout=MODEL_TIMEOUT_SECONDS,
            )
    return models


def is_busy_error(error: Exception) -> bool:
    """Whether the model is over its limit (429), overloaded (503), too slow (504) or its key is refused (401, 403)."""
    return bool(re.search(r"\b(401|403|429|503|504)\b", str(error))) or "timeout" in type(error).__name__.lower()


async def ask_models[Answer](
    step: str,
    messages: Sequence[BaseMessage],
    tools: Sequence[Any],
    read_answer: Callable[[AIMessage], Answer],
    emit: EmitEvent,
    must_use: str | None = None,
    first: str = "",
) -> Answer:
    """Ask each model in turn until one gives an answer that read_answer accepts.

    Models whose name starts with `first` go to the front, for a step they are better at.
    """
    # A model on your own computer is slower and has no replacement, so only the limit for the whole turn counts.
    is_local = get_settings().llm_provider == "ollama"
    step_ends_at = time.monotonic() + MAX_STEP_SECONDS
    for name, model in sorted(get_models().items(), key=lambda item: not item[0].startswith(first)):
        if resting_until.get(name, 0) > time.monotonic():
            continue
        started = time.monotonic()
        if started >= step_ends_at and not is_local:
            break
        try:
            async with asyncio.timeout(None if is_local else min(MAX_MODEL_SECONDS, step_ends_at - started)):
                message = await model.bind_tools(tools, tool_choice=must_use).ainvoke(list(messages))
            answer = read_answer(message)
        except Exception as error:  # Each provider raises its own error types, and any of them means "try the next".
            logger.warning("Model %s failed at %s: %s", name, step, type(error).__name__)
            if is_busy_error(error):
                failures = failures_in_a_row.get(name, 0)
                resting_until[name] = time.monotonic() + min(REST_SECONDS * 2**failures, MAX_REST_SECONDS)
                failures_in_a_row[name] = failures + 1
            continue
        failures_in_a_row.pop(name, None)
        usage = message.usage_metadata or {}
        emit(
            "model",
            {
                "step": step,
                "name": name.partition("#")[0],
                "input_tokens": usage.get("input_tokens", 0),
                "output_tokens": usage.get("output_tokens", 0),
                "milliseconds": round((time.monotonic() - started) * 1000),
            },
        )
        return answer
    raise AllModelsFailedError(f"No model could answer at {step}.")
