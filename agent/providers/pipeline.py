from __future__ import annotations

from livekit.agents import AgentSession
from livekit.plugins import deepgram, openai, elevenlabs, silero

from config.settings import Settings
from config.voices import ELEVENLABS_VOICES


def create_pipeline_session(settings: Settings, voice_key: str = "default") -> AgentSession:
    voice_id = ELEVENLABS_VOICES.get(voice_key, ELEVENLABS_VOICES["default"])
    return AgentSession(
        stt=deepgram.STT(
            model=settings.fallback_stt_model,
            api_key=settings.deepgram_api_key,
        ),
        llm=openai.LLM(
            model=settings.fallback_llm_model,
            api_key=settings.openai_api_key,
        ),
        tts=elevenlabs.TTS(
            voice=elevenlabs.Voice(id=voice_id),
            api_key=settings.elevenlabs_api_key,
        ),
        vad=silero.VAD.load(),
    )
