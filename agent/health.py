from __future__ import annotations

import logging
import time
from collections import deque
from dataclasses import dataclass

from config.settings import Settings

logger = logging.getLogger(__name__)


@dataclass
class _RequestRecord:
    timestamp: float
    is_error: bool


class HealthMonitor:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._records: deque[_RequestRecord] = deque()
        self._consecutive_connection_failures = 0
        self._in_fallback = False
        self._recovery_pings = 0

    def record_success(self) -> None:
        self._consecutive_connection_failures = 0
        self._records.append(_RequestRecord(timestamp=time.monotonic(), is_error=False))
        self._prune_old_records()

    def record_error(self) -> None:
        self._records.append(_RequestRecord(timestamp=time.monotonic(), is_error=True))
        self._prune_old_records()

    def record_connection_failure(self) -> None:
        self._consecutive_connection_failures += 1
        if self._consecutive_connection_failures >= self._settings.consecutive_failures_threshold:
            self._enter_fallback("consecutive connection failures")

    def record_recovery_ping_success(self) -> None:
        self._recovery_pings += 1
        if self._recovery_pings >= self._settings.recovery_pings_required:
            self._exit_fallback()

    def is_primary_healthy(self) -> bool:
        return not self._in_fallback

    def should_use_fallback(self) -> bool:
        if self._in_fallback:
            return True
        error_rate = self._current_error_rate()
        if error_rate > self._settings.error_rate_threshold:
            self._enter_fallback(f"error rate {error_rate:.0%}")
            return True
        return False

    def _current_error_rate(self) -> float:
        self._prune_old_records()
        if not self._records:
            return 0.0
        errors = sum(1 for r in self._records if r.is_error)
        return errors / len(self._records)

    def _prune_old_records(self) -> None:
        cutoff = time.monotonic() - self._settings.error_window_seconds
        while self._records and self._records[0].timestamp < cutoff:
            self._records.popleft()

    def _enter_fallback(self, reason: str) -> None:
        if not self._in_fallback:
            logger.warning(f"Switching to fallback: {reason}")
            self._in_fallback = True
            self._recovery_pings = 0

    def _exit_fallback(self) -> None:
        logger.info("Primary recovered, switching back from fallback")
        self._in_fallback = False
        self._recovery_pings = 0
        self._consecutive_connection_failures = 0
        self._records.clear()
