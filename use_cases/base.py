from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class UseCase:
    name: str
    system_prompt: str
    tools: list[Any] = field(default_factory=list)
    voice: str = "default"
    guardrails: list[str] = field(default_factory=list)
