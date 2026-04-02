import pytest
import time
from agent.health import HealthMonitor
from config.settings import Settings


@pytest.fixture
def monitor():
    settings = Settings(
        error_rate_threshold=0.5,
        consecutive_failures_threshold=3,
        recovery_pings_required=3,
        error_window_seconds=60.0,
    )
    return HealthMonitor(settings)


def test_starts_healthy(monitor):
    assert monitor.is_primary_healthy() is True
    assert monitor.should_use_fallback() is False


def test_single_error_stays_healthy(monitor):
    monitor.record_error()
    assert monitor.is_primary_healthy() is True


def test_consecutive_failures_triggers_fallback(monitor):
    monitor.record_connection_failure()
    monitor.record_connection_failure()
    monitor.record_connection_failure()
    assert monitor.should_use_fallback() is True


def test_high_error_rate_triggers_fallback(monitor):
    # Record 6 errors and 4 successes = 60% error rate
    for _ in range(6):
        monitor.record_error()
    for _ in range(4):
        monitor.record_success()
    assert monitor.should_use_fallback() is True


def test_low_error_rate_stays_healthy(monitor):
    # Record 2 errors and 8 successes = 20% error rate
    for _ in range(2):
        monitor.record_error()
    for _ in range(8):
        monitor.record_success()
    assert monitor.should_use_fallback() is False


def test_recovery_requires_multiple_pings(monitor):
    # Trigger fallback
    monitor.record_connection_failure()
    monitor.record_connection_failure()
    monitor.record_connection_failure()
    assert monitor.should_use_fallback() is True

    # Partial recovery — not enough
    monitor.record_recovery_ping_success()
    monitor.record_recovery_ping_success()
    assert monitor.should_use_fallback() is True

    # Full recovery
    monitor.record_recovery_ping_success()
    assert monitor.should_use_fallback() is False


def test_connection_failure_resets_on_success(monitor):
    monitor.record_connection_failure()
    monitor.record_connection_failure()
    monitor.record_success()  # resets consecutive count
    monitor.record_connection_failure()
    # Only 1 consecutive failure, not 3
    assert monitor.should_use_fallback() is False
