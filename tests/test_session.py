import pytest
from unittest.mock import patch, MagicMock
from agent.session import create_session
from agent.health import HealthMonitor
from config.settings import Settings


@pytest.fixture
def settings():
    return Settings(
        google_api_key="test-google",
        openai_api_key="test-openai",
        deepgram_api_key="test-deepgram",
        elevenlabs_api_key="test-elevenlabs",
    )


@pytest.fixture
def healthy_monitor(settings):
    return HealthMonitor(settings)


@pytest.fixture
def unhealthy_monitor(settings):
    m = HealthMonitor(settings)
    m.record_connection_failure()
    m.record_connection_failure()
    m.record_connection_failure()
    return m


@patch("agent.session.create_gemini_session")
def test_uses_gemini_when_healthy(mock_gemini, settings, healthy_monitor):
    mock_gemini.return_value = MagicMock()
    create_session(settings, healthy_monitor, voice_key="default")
    mock_gemini.assert_called_once_with(settings, "default")


@patch("agent.session.create_pipeline_session")
def test_uses_pipeline_when_unhealthy(mock_pipeline, settings, unhealthy_monitor):
    mock_pipeline.return_value = MagicMock()
    create_session(settings, unhealthy_monitor, voice_key="default")
    mock_pipeline.assert_called_once_with(settings, "default")
