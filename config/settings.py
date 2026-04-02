from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    # LiveKit
    livekit_url: str = ""
    livekit_api_key: str = ""
    livekit_api_secret: str = ""

    # Primary: Gemini
    google_api_key: str = ""

    # Fallback
    openai_api_key: str = ""
    deepgram_api_key: str = ""
    elevenlabs_api_key: str = ""

    # Gemini Realtime model
    gemini_model: str = "gemini-3.1-flash-live-preview"
    gemini_voice: str = "Puck"

    # Fallback models
    fallback_llm_model: str = "gpt-4o-mini"
    fallback_stt_model: str = "nova-3"
    fallback_tts_voice: str = "pNInz6obpgDQGcFmaJgB"  # ElevenLabs Adam

    # Health check thresholds
    health_check_interval: float = 30.0
    error_rate_threshold: float = 0.5
    consecutive_failures_threshold: int = 3
    recovery_pings_required: int = 3
    recovery_check_interval: float = 60.0
    error_window_seconds: float = 60.0

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            livekit_url=os.getenv("LIVEKIT_URL", ""),
            livekit_api_key=os.getenv("LIVEKIT_API_KEY", ""),
            livekit_api_secret=os.getenv("LIVEKIT_API_SECRET", ""),
            google_api_key=os.getenv("GOOGLE_API_KEY", ""),
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            deepgram_api_key=os.getenv("DEEPGRAM_API_KEY", ""),
            elevenlabs_api_key=os.getenv("ELEVENLABS_API_KEY", ""),
        )
