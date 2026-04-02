from __future__ import annotations

import logging

from livekit.agents import AgentSession

from agent.health import HealthMonitor
from agent.providers.gemini_realtime import create_gemini_session
from agent.providers.pipeline import create_pipeline_session
from config.settings import Settings

logger = logging.getLogger(__name__)


def create_session(
    settings: Settings,
    health_monitor: HealthMonitor,
    voice_key: str = "default",
) -> AgentSession:
    if health_monitor.should_use_fallback():
        logger.info("Using fallback pipeline (Deepgram + OpenAI + ElevenLabs)")
        return create_pipeline_session(settings, voice_key)

    logger.info("Using primary Gemini Realtime")
    return create_gemini_session(settings, voice_key)
