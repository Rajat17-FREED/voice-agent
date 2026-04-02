from __future__ import annotations

from livekit.agents import AgentSession
from livekit.plugins import google, silero

from config.settings import Settings
from config.voices import GEMINI_VOICES


def create_gemini_session(settings: Settings, voice_key: str = "default") -> AgentSession:
    voice = GEMINI_VOICES.get(voice_key, GEMINI_VOICES["default"])
    return AgentSession(
        llm=google.realtime.RealtimeModel(
            model=settings.gemini_model,
            voice=voice,
            api_key=settings.google_api_key,
        ),
        vad=silero.VAD.load(),
    )
