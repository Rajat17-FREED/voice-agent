import os
import pytest
from config.settings import Settings


def test_settings_loads_from_env(monkeypatch):
    monkeypatch.setenv("LIVEKIT_URL", "ws://test:7880")
    monkeypatch.setenv("LIVEKIT_API_KEY", "test-key")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "test-secret")
    monkeypatch.setenv("GOOGLE_API_KEY", "goog-key")
    monkeypatch.setenv("OPENAI_API_KEY", "oai-key")
    monkeypatch.setenv("DEEPGRAM_API_KEY", "dg-key")
    monkeypatch.setenv("ELEVENLABS_API_KEY", "el-key")

    s = Settings.from_env()
    assert s.livekit_url == "ws://test:7880"
    assert s.google_api_key == "goog-key"
    assert s.openai_api_key == "oai-key"
    assert s.deepgram_api_key == "dg-key"
    assert s.elevenlabs_api_key == "el-key"


def test_settings_defaults():
    s = Settings.from_env()
    assert s.health_check_interval == 30.0
    assert s.error_rate_threshold == 0.5
    assert s.consecutive_failures_threshold == 3
    assert s.recovery_pings_required == 3
    assert s.recovery_check_interval == 60.0
