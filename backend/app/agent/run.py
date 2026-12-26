"""Runs one chat turn and hands out its events while it works."""

import asyncio
import logging
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from langgraph.graph.state import CompiledStateGraph

from app.agent.mcp_client import build_tool_caller
from app.agent.spoken import build_spoken_reply, find_language
from app.agent.state import ChatContext
from app.agent.yesno import is_goodbye
from app.errors import TwiggyError
from app.schemas import ChatRequest, VoiceTurn
from app.services.hindi_letters import has_hindi_letters, write_in_english_letters
from app.services.speech import make_speech

logger = logging.getLogger(__name__)

Event = tuple[str, dict[str, Any]]


@dataclass
class Turn:
    """Everything sent for one message. It is kept for a while, so a page that lost its connection can read it again."""

    events: list[Event | None] = field(default_factory=list)
    news: asyncio.Event = field(default_factory=asyncio.Event)

    def add(self, event: Event | None) -> None:
        """Store an event and wake up everyone who is reading. None means the turn is over."""
        self.events.append(event)
        self.news.set()


# Turns that are running or ended a moment ago, by chat and turn id.
recent_turns: dict[str, Turn] = {}
SECONDS_TO_KEEP_TURN = 90
# A sign of life for the page while Genie works. When it stops, the page knows that the connection is dead.
SECONDS_BETWEEN_PINGS = 3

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
    graph: CompiledStateGraph, user_id: UUID, token: str, request: ChatRequest
) -> AsyncIterator[Event]:
    """Begin a turn and return its events. The turn finishes even if the user closes the page.

    A turn id that is already known starts nothing. It returns the events of that turn from the beginning.
    """
    message, voice = request.message, request.voice
    # The user id is part of the key, so nobody can open another person's chat by guessing its id.
    chat_key = f"{user_id}:{request.thread_id}"
    turn_key = f"{chat_key}:{request.turn_id}"
    if request.turn_id and turn_key in recent_turns:
        return read_events(recent_turns[turn_key])
    if chat_key in busy_chats:
        raise TwiggyError("CHAT_BUSY", "Genie is still answering your last message.", 409)
    busy_chats.add(chat_key)

    turn = Turn()
    if request.turn_id:
        recent_turns[turn_key] = turn
    # This turn's events by name. The spoken answer needs the cards.
    sent: dict[str, dict[str, Any]] = {}
    speaking: list[asyncio.Task[None]] = []

    def emit(name: str, details: dict[str, Any]) -> None:
        """Send one event to the page. The voice starts with the answer, and doesn't wait for the chat to be saved."""
        turn.add((name, details))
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
            context = ChatContext(call_tool=build_tool_caller(token, emit), emit=emit, weather=request.weather)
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
            turn.add(None)
            asyncio.get_running_loop().call_later(SECONDS_TO_KEEP_TURN, recent_turns.pop, turn_key, None)

    task = asyncio.create_task(run())
    running_turns.add(task)
    task.add_done_callback(running_turns.discard)
    return read_events(turn)


async def read_events(turn: Turn) -> AsyncIterator[Event]:
    """Hand out every event from the start until the turn ends, with a ping whenever nothing happens for a while."""
    position = 0
    while True:
        while position < len(turn.events):
            event = turn.events[position]
            position += 1
            if event is None:
                return
            yield event
        turn.news.clear()
        try:
            async with asyncio.timeout(SECONDS_BETWEEN_PINGS):
                await turn.news.wait()
        except TimeoutError:
            yield "ping", {}
