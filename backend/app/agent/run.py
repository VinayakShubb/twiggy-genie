"""Runs one chat turn and hands out its events while it works."""

import asyncio
import logging
from collections.abc import AsyncIterator
from typing import Any
from uuid import UUID

from langgraph.graph.state import CompiledStateGraph

from app.agent.mcp_client import build_tool_caller
from app.agent.spoken import build_spoken_reply, find_language
from app.agent.state import ChatContext
from app.agent.yesno import is_goodbye
from app.errors import TwiggyError
from app.schemas import VoiceTurn, Weather
from app.services.hindi_letters import has_hindi_letters, write_in_english_letters
from app.services.speech import make_speech

logger = logging.getLogger(__name__)

Event = tuple[str, dict[str, Any]]

# Chats that are being answered right now. Two turns at once could work on the same cart.
busy_chats: set[str] = set()
# Python may drop a running task that nothing points to, so they are kept here.
running_turns: set[asyncio.Task[None]] = set()

# Enough for the first voice to fail and a backup to answer. After that the browser speaks.
MAX_SPEECH_SECONDS = 12

# A normal answer takes about five seconds. This stops a turn that hangs, so the chat can be used again.
MAX_TURN_SECONDS = 45

FAILURE_TEXT = "Sorry, something went wrong on my side. Please check your cart and orders, then try again."


def start_turn(
    graph: CompiledStateGraph,
    user_id: UUID,
    token: str,
    thread_id: str,
    message: str,
    voice: VoiceTurn | None = None,
    weather: Weather | None = None,
) -> AsyncIterator[Event]:
    """Begin a turn and return its events. The turn finishes even if the user closes the page."""
    # The user id is part of the key, so nobody can open another person's chat by guessing its id.
    chat_key = f"{user_id}:{thread_id}"
    if chat_key in busy_chats:
        raise TwiggyError("CHAT_BUSY", "Genie is still answering your last message.", 409)
    busy_chats.add(chat_key)

    events: asyncio.Queue[Event | None] = asyncio.Queue()
    # This turn's events by name. The spoken answer needs the cards.
    sent: dict[str, dict[str, Any]] = {}
    speaking: list[asyncio.Task[None]] = []

    def emit(name: str, details: dict[str, Any]) -> None:
        """Send one event to the page. The voice starts with the answer, and doesn't wait for the chat to be saved."""
        events.put_nowait((name, details))
        sent[name] = details
        if name == "message" and voice:
            speaking.append(asyncio.create_task(speak(voice)))

    async def speak(voice: VoiceTurn) -> None:
        """Send the spoken answer. Without sound, the page reads the words itself."""
        text = sent["message"]["text"]
        language = find_language(message, voice.last_language, voice.spoken_language)
        words, spoken_language, sound = text, "en", {}
        try:
            words, spoken_language = await build_spoken_reply(sent, text, language, emit, voice.spoken_language == "hi")
            async with asyncio.timeout(MAX_SPEECH_SECONDS):
                sound = await make_speech(words, spoken_language) or {}
        except TimeoutError:
            logger.warning("The voice took too long, so the browser speaks.")
        except Exception:
            # The order may already be placed, so a voice problem must not look like a failed turn.
            logger.exception("The spoken answer failed.")
        emit("speech", {"text": words, "spoken_language": spoken_language, "language": language, "is_goodbye": is_goodbye(message), **sound})

    async def run() -> None:
        """Walk through the graph once."""
        try:
            context = ChatContext(call_tool=build_tool_caller(token, emit), emit=emit, weather=weather)
            settings = {"configurable": {"thread_id": chat_key}}
            # The model also reads the Hindi itself, whether it was spoken or typed.
            original = (voice and voice.original_words) or message
            question = {
                "message": write_in_english_letters(message),
                "spoken_words": original if has_hindi_letters(original) else None,
            }
            async with asyncio.timeout(MAX_TURN_SECONDS):
                await graph.ainvoke(question, settings, context=context, durability="exit")
            await asyncio.gather(*speaking)
        except Exception:
            # The page is already receiving events, so the error is logged here and explained in the chat.
            logger.exception("A chat turn failed.")
            emit("error", {"message": FAILURE_TEXT})
        finally:
            busy_chats.discard(chat_key)
            emit("done", {})
            events.put_nowait(None)

    task = asyncio.create_task(run())
    running_turns.add(task)
    task.add_done_callback(running_turns.discard)
    return read_events(events)


async def read_events(events: "asyncio.Queue[Event | None]") -> AsyncIterator[Event]:
    """Hand out events until the turn ends."""
    while (event := await events.get()) is not None:
        yield event
