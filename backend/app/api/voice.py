"""The voice route. It only turns speech into text, and never orders anything."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.auth import get_current_user
from app.errors import TwiggyError
from app.models import User
from app.schemas import VoiceResponse
from app.agent.spoken import choose_words_to_show
from app.agent.yesno import choose_words_to_read
from app.services.voice import MAX_AUDIO_BYTES, transcribe

router = APIRouter(prefix="/api/voice", tags=["voice"])


@router.post("")
async def voice(request: Request, user: Annotated[User, Depends(get_current_user)]) -> VoiceResponse:
    """Send a recording as the request body and get back what was said. The recording is not saved."""
    audio = b""
    async for piece in request.stream():
        audio += piece
        # Stop reading early, so a huge upload can't fill the memory.
        if len(audio) > MAX_AUDIO_BYTES:
            raise TwiggyError("AUDIO_SIZE", "That recording was too long. Please try a shorter one.", 413)
    heard = await transcribe(audio, request.headers.get("content-type", ""))
    return VoiceResponse(
        text=choose_words_to_read(heard.text, heard.original),
        language=heard.language,
        shown_as=choose_words_to_show(heard),
        original=heard.original and heard.original[:1000],
    )
