from __future__ import annotations

import importlib
import logging
from typing import Any

from use_cases.base import UseCase

logger = logging.getLogger(__name__)

USE_CASE_MODULES = [
    "use_cases.general_inquiry",
    "use_cases.debt_counseling",
    "use_cases.payment_support",
    "use_cases.credit_education",
]

DEFAULT_USE_CASE = "general_inquiry"


class UseCaseRouter:
    def __init__(self) -> None:
        self._use_cases: dict[str, UseCase] = {}
        self._load_use_cases()

    def _load_use_cases(self) -> None:
        for module_path in USE_CASE_MODULES:
            try:
                module = importlib.import_module(module_path)
                uc: UseCase = module.use_case
                self._use_cases[uc.name] = uc
                logger.info(f"Loaded use case: {uc.name}")
            except Exception:
                logger.exception(f"Failed to load use case from {module_path}")

    def available_use_cases(self) -> list[str]:
        return list(self._use_cases.keys())

    def get(self, name: str) -> UseCase:
        uc = self._use_cases.get(name)
        if uc is None:
            logger.warning(f"Use case '{name}' not found, falling back to '{DEFAULT_USE_CASE}'")
            return self._use_cases[DEFAULT_USE_CASE]
        return uc

    def from_metadata(self, metadata: dict[str, Any]) -> UseCase:
        use_case_name = metadata.get("use_case", DEFAULT_USE_CASE)
        return self.get(use_case_name)
