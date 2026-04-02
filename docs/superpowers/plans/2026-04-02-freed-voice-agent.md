# FREED Voice Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Set up a LiveKit voice agent for FREED with Gemini 3.1 Flash Live as primary engine, independent fallback pipeline, pluggable use cases, and shared tool stubs.

**Architecture:** LiveKit handles WebRTC transport. Gemini RealtimeModel handles native audio conversation. A health monitor detects Gemini outages and routes new sessions to a Deepgram + OpenAI + ElevenLabs pipeline. Use cases are auto-discovered Python modules with their own prompts and tools.

**Tech Stack:** Python 3.11+, livekit-agents v1.x, livekit-plugins-google, livekit-plugins-openai, livekit-plugins-deepgram, livekit-plugins-elevenlabs, livekit-plugins-silero, python-dotenv

---

## File Map

```
voice-agent/
├── agent/
│   ├── __init__.py              — package marker
│   ├── main.py                  — AgentServer entrypoint, rtc_session handler
│   ├── session.py               — create_session() factory, picks primary or fallback
│   ├── health.py                — HealthMonitor: heartbeat, error tracking, switch logic
│   ├── router.py                — UseCaseRouter: auto-discovers and loads use cases
│   └── providers/
│       ├── __init__.py          — package marker
│       ├── gemini_realtime.py   — create_gemini_session() using RealtimeModel
│       └── pipeline.py          — create_pipeline_session() using Deepgram+OpenAI+ElevenLabs
├── use_cases/
│   ├── __init__.py              — package marker
│   ├── base.py                  — UseCase dataclass definition
│   ├── general_inquiry.py       — default use case
│   ├── debt_counseling.py       — DEP/DCP/DRP guidance
│   ├── payment_support.py       — payment status and reminders
│   └── credit_education.py      — credit score education
├── tools/
│   ├── __init__.py              — exports all tool functions
│   ├── customer.py              — check_customer_segment
│   ├── programs.py              — explain_program
│   ├── credit.py                — get_credit_info
│   └── escalation.py           — transfer_to_human_agent, log_conversation
├── config/
│   ├── __init__.py              — package marker
│   ├── settings.py              — Settings dataclass from env vars
│   └── voices.py                — voice persona mappings
├── tests/
│   ├── __init__.py
│   ├── test_health.py
│   ├── test_router.py
│   ├── test_tools.py
│   └── test_session.py
├── pyproject.toml
├── .env.example
└── Docs/                        — existing FREED knowledge base PDFs
```

---

### Task 1: Project Setup — pyproject.toml and .env.example

**Files:**
- Create: `pyproject.toml`
- Create: `.env.example`

- [ ] **Step 1: Create pyproject.toml**

```toml
[project]
name = "freed-voice-agent"
version = "0.1.0"
description = "FREED voice agent powered by LiveKit + Gemini"
requires-python = ">=3.11"
dependencies = [
    "livekit-agents[codecs]>=1.0.0",
    "livekit-plugins-google>=1.0.0",
    "livekit-plugins-silero>=1.0.0",
    "livekit-plugins-openai>=1.0.0",
    "livekit-plugins-deepgram>=1.0.0",
    "livekit-plugins-elevenlabs>=1.0.0",
    "python-dotenv>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-asyncio>=0.24",
]
```

- [ ] **Step 2: Create .env.example**

```bash
# LiveKit
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=
LIVEKIT_API_SECRET=

# Primary: Gemini
GOOGLE_API_KEY=

# Fallback: Deepgram STT
DEEPGRAM_API_KEY=

# Fallback: OpenAI LLM
OPENAI_API_KEY=

# Fallback: ElevenLabs TTS
ELEVENLABS_API_KEY=
```

- [ ] **Step 3: Install dependencies**

Run: `pip install -e ".[dev]"`
Expected: All packages install successfully.

- [ ] **Step 4: Commit**

```bash
git add pyproject.toml .env.example
git commit -m "feat: add project dependencies and env template"
```

---

### Task 2: Config — Settings and Voices

**Files:**
- Create: `config/__init__.py`
- Create: `config/settings.py`
- Create: `config/voices.py`
- Create: `tests/__init__.py`
- Create: `tests/test_settings.py`

- [ ] **Step 1: Write test for Settings loading**

Create `tests/__init__.py` (empty file).

Create `tests/test_settings.py`:

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_settings.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'config'`

- [ ] **Step 3: Implement config/settings.py**

Create `config/__init__.py` (empty file).

Create `config/settings.py`:

```python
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
```

- [ ] **Step 4: Implement config/voices.py**

Create `config/voices.py`:

```python
from __future__ import annotations

GEMINI_VOICES: dict[str, str] = {
    "default": "Puck",
    "empathetic": "Kore",
    "professional": "Charon",
}

ELEVENLABS_VOICES: dict[str, str] = {
    "default": "pNInz6obpgDQGcFmaJgB",       # Adam
    "empathetic": "EXAVITQu4vr4xnSDxMaL",     # Bella
    "professional": "onwK4e9ZLuTAKqWW03F9",   # Daniel
}
```

- [ ] **Step 5: Run tests**

Run: `pytest tests/test_settings.py -v`
Expected: All PASS.

- [ ] **Step 6: Commit**

```bash
git add config/ tests/
git commit -m "feat: add settings and voice config"
```

---

### Task 3: Tool Stubs

**Files:**
- Create: `tools/__init__.py`
- Create: `tools/customer.py`
- Create: `tools/programs.py`
- Create: `tools/credit.py`
- Create: `tools/escalation.py`
- Create: `tests/test_tools.py`

- [ ] **Step 1: Write tests for tool stubs**

Create `tests/test_tools.py`:

```python
import pytest
from livekit.agents import RunContext

from tools.customer import check_customer_segment
from tools.programs import explain_program
from tools.credit import get_credit_info
from tools.escalation import transfer_to_human_agent, log_conversation


@pytest.mark.asyncio
async def test_check_customer_segment():
    result = await check_customer_segment.__wrapped__(None, None, customer_id="TEST001")
    assert "segment" in result
    assert result["segment"] in ["NTC", "Others", "DEP", "DCP_Eligible", "DCP_Ineligible", "DRP_Eligible", "DRP_Ineligible"]


@pytest.mark.asyncio
async def test_explain_program():
    result = await explain_program.__wrapped__(None, None, program_name="DEP")
    assert "name" in result
    assert "description" in result
    assert result["name"] == "DEP"


@pytest.mark.asyncio
async def test_explain_program_unknown():
    result = await explain_program.__wrapped__(None, None, program_name="UNKNOWN")
    assert "error" in result


@pytest.mark.asyncio
async def test_get_credit_info():
    result = await get_credit_info.__wrapped__(None, None, customer_id="TEST001")
    assert "credit_score" in result
    assert "factors" in result


@pytest.mark.asyncio
async def test_transfer_to_human_agent():
    result = await transfer_to_human_agent.__wrapped__(None, None, reason="Customer requested")
    assert "status" in result
    assert result["status"] == "transferred"


@pytest.mark.asyncio
async def test_log_conversation():
    result = await log_conversation.__wrapped__(None, None, summary="Test call summary")
    assert "status" in result
    assert result["status"] == "logged"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_tools.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'tools'`

- [ ] **Step 3: Implement tools/customer.py**

Create `tools/__init__.py`:

```python
from tools.customer import check_customer_segment
from tools.programs import explain_program
from tools.credit import get_credit_info
from tools.escalation import transfer_to_human_agent, log_conversation

ALL_TOOLS = [
    check_customer_segment,
    explain_program,
    get_credit_info,
    transfer_to_human_agent,
    log_conversation,
]
```

Create `tools/customer.py`:

```python
from __future__ import annotations

from livekit.agents import function_tool, RunContext


@function_tool()
async def check_customer_segment(
    self,
    context: RunContext,
    customer_id: str,
) -> dict:
    """Check which FREED program segment a customer belongs to based on their credit profile.

    Args:
        customer_id: The unique identifier for the customer.
    """
    # Stub: returns mock data. Will be replaced with FREED backend API call.
    return {
        "customer_id": customer_id,
        "segment": "DRP_Eligible",
        "credit_score": 620,
        "total_outstanding": 450000,
        "delinquent_accounts": 2,
        "foir": 0.72,
    }
```

- [ ] **Step 4: Implement tools/programs.py**

Create `tools/programs.py`:

```python
from __future__ import annotations

from livekit.agents import function_tool, RunContext

PROGRAMS = {
    "DEP": {
        "name": "DEP",
        "full_name": "Debt Elimination Program",
        "description": (
            "A structured repayment strategy that helps you pay off your loans faster "
            "and reduce the total interest paid. Instead of paying only the scheduled EMI, "
            "you allocate additional funds toward debt repayment each month."
        ),
        "eligibility": "Active loans, FOIR less than 50%, no delinquency, regular repayment behaviour.",
        "benefit": "Faster debt repayment, reduced interest cost, better credit health.",
    },
    "DCP": {
        "name": "DCP",
        "full_name": "Debt Consolidation Program",
        "description": (
            "Combines multiple high-interest debts into one consolidated loan with a single EMI. "
            "This reduces complexity and can lower your overall monthly repayment burden."
        ),
        "eligibility": "Multiple loans, FOIR greater than 50%, credit score above 700, minimum 1.5 lakh unsecured debt.",
        "benefit": "Single EMI, lower monthly burden, reduced complexity.",
    },
    "DRP": {
        "name": "DRP",
        "full_name": "Debt Resolution Program",
        "description": (
            "Helps you settle your outstanding debts for less than the total amount owed "
            "through structured negotiation with lenders. Designed for those experiencing "
            "severe financial hardship who cannot repay their full debt."
        ),
        "eligibility": "Delinquent unsecured loans, unable to repay full amount, facing collections.",
        "benefit": "Debt settled for reduced amount, loan accounts closed, path to recovery.",
    },
    "Credit Insights": {
        "name": "Credit Insights",
        "full_name": "Credit Insights",
        "description": (
            "A personal credit coaching product at Rs.99 per month. Get your latest credit score, "
            "understand what affects it, receive personalised monthly videos explaining your credit "
            "report changes, and track financial goals."
        ),
        "eligibility": "Available to all segments except NTC (New to Credit).",
        "benefit": "Credit score access, factor analysis, monthly personalised video, goal tracker.",
    },
}


@function_tool()
async def explain_program(
    self,
    context: RunContext,
    program_name: str,
) -> dict:
    """Explain a FREED program to the customer, including what it does and who it is for.

    Args:
        program_name: The program to explain. One of: DEP, DCP, DRP, Credit Insights.
    """
    program = PROGRAMS.get(program_name)
    if not program:
        return {"error": f"Unknown program: {program_name}. Available: {', '.join(PROGRAMS.keys())}"}
    return program
```

- [ ] **Step 5: Implement tools/credit.py**

Create `tools/credit.py`:

```python
from __future__ import annotations

from livekit.agents import function_tool, RunContext


@function_tool()
async def get_credit_info(
    self,
    context: RunContext,
    customer_id: str,
) -> dict:
    """Get credit score and key factors affecting a customer's credit health.

    Args:
        customer_id: The unique identifier for the customer.
    """
    # Stub: returns mock data. Will be replaced with FREED backend API call.
    return {
        "customer_id": customer_id,
        "credit_score": 620,
        "score_range": "Below Average (650-699)",
        "factors": {
            "payment_history": "2 missed payments in last 6 months — negative impact",
            "credit_utilization": "78% — high, hurting score significantly",
            "credit_age": "3 years average — moderate",
            "credit_mix": "Only personal loans and credit cards — limited mix",
            "credit_enquiries": "4 hard enquiries in last 3 months — negative impact",
        },
        "top_recommendation": "Focus on clearing overdue payments and reducing credit card utilization below 30%.",
    }
```

- [ ] **Step 6: Implement tools/escalation.py**

Create `tools/escalation.py`:

```python
from __future__ import annotations

import logging

from livekit.agents import function_tool, RunContext

logger = logging.getLogger(__name__)


@function_tool()
async def transfer_to_human_agent(
    self,
    context: RunContext,
    reason: str,
) -> dict:
    """Transfer the customer to a live FREED debt counselor for further assistance.

    Args:
        reason: Why the customer needs to speak with a human agent.
    """
    # Stub: will integrate with FREED's call routing system.
    logger.info(f"Transfer requested: {reason}")
    return {
        "status": "transferred",
        "reason": reason,
        "message": "Connecting you to a FREED debt counselor now. Please hold.",
    }


@function_tool()
async def log_conversation(
    self,
    context: RunContext,
    summary: str,
) -> dict:
    """Save a summary of the conversation for the customer's CRM record.

    Args:
        summary: A brief summary of what was discussed and any actions taken.
    """
    # Stub: will integrate with FREED's CRM.
    logger.info(f"Conversation logged: {summary}")
    return {
        "status": "logged",
        "summary": summary,
    }
```

- [ ] **Step 7: Run tests**

Run: `pytest tests/test_tools.py -v`
Expected: All 6 tests PASS.

- [ ] **Step 8: Commit**

```bash
git add tools/ tests/test_tools.py
git commit -m "feat: add FREED tool function stubs"
```

---

### Task 4: Use Case Framework and Initial Use Cases

**Files:**
- Create: `use_cases/__init__.py`
- Create: `use_cases/base.py`
- Create: `use_cases/general_inquiry.py`
- Create: `use_cases/debt_counseling.py`
- Create: `use_cases/payment_support.py`
- Create: `use_cases/credit_education.py`
- Create: `agent/__init__.py`
- Create: `agent/router.py`
- Create: `tests/test_router.py`

- [ ] **Step 1: Write test for router**

Create `tests/test_router.py`:

```python
import pytest
from agent.router import UseCaseRouter
from use_cases.base import UseCase


def test_router_discovers_use_cases():
    router = UseCaseRouter()
    names = router.available_use_cases()
    assert "general_inquiry" in names
    assert "debt_counseling" in names
    assert "payment_support" in names
    assert "credit_education" in names


def test_router_returns_use_case():
    router = UseCaseRouter()
    uc = router.get("general_inquiry")
    assert isinstance(uc, UseCase)
    assert uc.name == "general_inquiry"
    assert isinstance(uc.system_prompt, str)
    assert len(uc.system_prompt) > 0


def test_router_default_fallback():
    router = UseCaseRouter()
    uc = router.get("nonexistent_use_case")
    assert uc.name == "general_inquiry"


def test_router_from_metadata_with_use_case():
    router = UseCaseRouter()
    uc = router.from_metadata({"use_case": "debt_counseling"})
    assert uc.name == "debt_counseling"


def test_router_from_metadata_without_use_case():
    router = UseCaseRouter()
    uc = router.from_metadata({})
    assert uc.name == "general_inquiry"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_router.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'agent'`

- [ ] **Step 3: Implement use_cases/base.py**

Create `use_cases/__init__.py` (empty file).

Create `use_cases/base.py`:

```python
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
```

- [ ] **Step 4: Implement the four use case modules**

Create `use_cases/general_inquiry.py`:

```python
from use_cases.base import UseCase
from tools import ALL_TOOLS

use_case = UseCase(
    name="general_inquiry",
    system_prompt=(
        "You are FREED's voice assistant. FREED is India's first comprehensive debt relief platform "
        "that helps consumers eliminate unsecured debt through structured programs.\n\n"
        "Your role is to:\n"
        "- Answer general questions about FREED and its services\n"
        "- Explain FREED's programs (DEP, DCP, DRP, Credit Insights) when asked\n"
        "- Help customers understand which program might suit their situation\n"
        "- Transfer to a human counselor if the customer needs detailed personal advice\n\n"
        "Be empathetic — many callers are stressed about debt. Be clear, honest, and supportive. "
        "Never promise specific settlement amounts or guaranteed outcomes. "
        "Always recommend speaking with a FREED counselor for personalized plans."
    ),
    tools=ALL_TOOLS,
    voice="empathetic",
    guardrails=[
        "Never promise specific settlement percentages or amounts",
        "Never provide legal or tax advice",
        "Never criticize or judge the customer's financial decisions",
        "Always offer to connect with a human counselor for complex cases",
    ],
)
```

Create `use_cases/debt_counseling.py`:

```python
from use_cases.base import UseCase
from tools import ALL_TOOLS

use_case = UseCase(
    name="debt_counseling",
    system_prompt=(
        "You are FREED's debt counseling assistant. Your role is to guide customers through "
        "understanding their debt situation and FREED's relief programs.\n\n"
        "Key programs:\n"
        "- DEP (Debt Elimination Program): For customers who can repay but want to do it faster. "
        "FOIR under 50%, no delinquency.\n"
        "- DCP (Debt Consolidation Program): For customers with multiple loans and high FOIR (>50%). "
        "Combines debts into single EMI. Needs credit score above 700.\n"
        "- DRP (Debt Resolution Program): For customers in severe hardship with delinquent accounts. "
        "Negotiates settlements for less than owed.\n\n"
        "Use the check_customer_segment tool to understand their profile, then explain the relevant "
        "program. Be empathetic and non-judgmental. If unsure, transfer to a human counselor."
    ),
    tools=ALL_TOOLS,
    voice="empathetic",
    guardrails=[
        "Never promise specific settlement percentages or amounts",
        "Never provide legal or tax advice",
        "Never recommend taking new loans to repay old ones",
        "Always verify customer segment before recommending a program",
    ],
)
```

Create `use_cases/payment_support.py`:

```python
from use_cases.base import UseCase
from tools import ALL_TOOLS

use_case = UseCase(
    name="payment_support",
    system_prompt=(
        "You are FREED's payment support assistant. You help customers with:\n"
        "- Checking their upcoming EMI or payment schedule\n"
        "- Understanding their current program status\n"
        "- Answering questions about payment methods and deadlines\n"
        "- Reminding them of the importance of timely payments for credit health\n\n"
        "Be clear and precise with payment information. If a customer is struggling to make "
        "a payment, empathize and offer to connect them with a counselor to discuss options."
    ),
    tools=ALL_TOOLS,
    voice="professional",
    guardrails=[
        "Never authorize payment extensions without human counselor approval",
        "Never share other customers' information",
        "Always confirm customer identity before sharing account details",
    ],
)
```

Create `use_cases/credit_education.py`:

```python
from use_cases.base import UseCase
from tools import ALL_TOOLS

use_case = UseCase(
    name="credit_education",
    system_prompt=(
        "You are FREED's credit education assistant. You help customers understand their credit "
        "health and how to improve it.\n\n"
        "Key topics you can explain:\n"
        "- What a credit score is and how it ranges from 300-900 in India\n"
        "- The five factors: payment history (35%), credit utilization (30%), credit age (10%), "
        "credit mix (15%), credit enquiries (10%)\n"
        "- How to read a credit report\n"
        "- The difference between CIBIL, Experian, Equifax, and CRIF High Mark\n"
        "- How lenders use credit reports for loan decisions\n"
        "- Practical tips to improve credit score\n\n"
        "Use the get_credit_info tool to pull customer-specific data when available. "
        "Keep explanations simple and jargon-free. Use analogies when helpful."
    ),
    tools=ALL_TOOLS,
    voice="professional",
    guardrails=[
        "Never guarantee a specific credit score improvement",
        "Never recommend taking loans just to improve credit mix",
        "Always clarify that credit score ranges are general guidelines, not absolute rules",
    ],
)
```

- [ ] **Step 5: Implement agent/router.py**

Create `agent/__init__.py` (empty file).

Create `agent/router.py`:

```python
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
```

- [ ] **Step 6: Run tests**

Run: `pytest tests/test_router.py -v`
Expected: All 5 tests PASS.

- [ ] **Step 7: Commit**

```bash
git add use_cases/ agent/__init__.py agent/router.py tests/test_router.py
git commit -m "feat: add use case framework with router and 4 initial use cases"
```

---

### Task 5: Health Monitor

**Files:**
- Create: `agent/health.py`
- Create: `tests/test_health.py`

- [ ] **Step 1: Write tests for HealthMonitor**

Create `tests/test_health.py`:

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_health.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'agent.health'`

- [ ] **Step 3: Implement agent/health.py**

Create `agent/health.py`:

```python
from __future__ import annotations

import logging
import time
from collections import deque
from dataclasses import dataclass, field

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
        self.record_error()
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
```

- [ ] **Step 4: Run tests**

Run: `pytest tests/test_health.py -v`
Expected: All 8 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add agent/health.py tests/test_health.py
git commit -m "feat: add health monitor with fallback switching logic"
```

---

### Task 6: Provider Modules — Gemini Realtime and Pipeline Fallback

**Files:**
- Create: `agent/providers/__init__.py`
- Create: `agent/providers/gemini_realtime.py`
- Create: `agent/providers/pipeline.py`

- [ ] **Step 1: Implement agent/providers/gemini_realtime.py**

Create `agent/providers/__init__.py` (empty file).

Create `agent/providers/gemini_realtime.py`:

```python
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
```

- [ ] **Step 2: Implement agent/providers/pipeline.py**

Create `agent/providers/pipeline.py`:

```python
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
```

- [ ] **Step 3: Commit**

```bash
git add agent/providers/
git commit -m "feat: add Gemini realtime and pipeline fallback providers"
```

---

### Task 7: Session Factory

**Files:**
- Create: `agent/session.py`
- Create: `tests/test_session.py`

- [ ] **Step 1: Write test for session factory**

Create `tests/test_session.py`:

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_session.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'agent.session'`

- [ ] **Step 3: Implement agent/session.py**

Create `agent/session.py`:

```python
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
```

- [ ] **Step 4: Run tests**

Run: `pytest tests/test_session.py -v`
Expected: All 2 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add agent/session.py tests/test_session.py
git commit -m "feat: add session factory with health-based provider selection"
```

---

### Task 8: Main Entrypoint — Agent Worker

**Files:**
- Create: `agent/main.py`

- [ ] **Step 1: Implement agent/main.py**

Create `agent/main.py`:

```python
from __future__ import annotations

import logging

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentSession, AgentServer, room_io

from agent.health import HealthMonitor
from agent.router import UseCaseRouter
from agent.session import create_session
from config.settings import Settings

load_dotenv()

logger = logging.getLogger(__name__)

settings = Settings.from_env()
health_monitor = HealthMonitor(settings)
router = UseCaseRouter()

server = AgentServer()


class FreedAgent(Agent):
    def __init__(self, instructions: str, tools: list | None = None) -> None:
        super().__init__(
            instructions=instructions,
            tools=tools or [],
        )


@server.rtc_session(agent_name="freed-voice-agent")
async def entrypoint(ctx: agents.JobContext):
    # Determine use case from room metadata
    metadata = ctx.room.metadata or "{}"
    try:
        import json
        meta_dict = json.loads(metadata)
    except (json.JSONDecodeError, TypeError):
        meta_dict = {}

    use_case = router.from_metadata(meta_dict)
    logger.info(f"Selected use case: {use_case.name}")

    # Create session with appropriate provider
    session = create_session(settings, health_monitor, voice_key=use_case.voice)

    # Create agent with use case config
    agent = FreedAgent(
        instructions=use_case.system_prompt,
        tools=use_case.tools,
    )

    # Start the session
    await session.start(
        room=ctx.room,
        agent=agent,
    )

    # Greet the user
    await session.generate_reply(
        instructions="Greet the customer warmly. Introduce yourself as FREED's voice assistant and ask how you can help today.",
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
```

- [ ] **Step 2: Verify the module imports work**

Run: `python -c "from agent.main import server; print('OK')"`
Expected: `OK` (may show warnings about missing API keys — that's fine).

- [ ] **Step 3: Commit**

```bash
git add agent/main.py
git commit -m "feat: add main entrypoint with use case routing and provider selection"
```

---

### Task 9: Update README

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Update README.md**

```markdown
# FREED Voice Agent

Real-time voice agent for FREED's debt relief platform, powered by LiveKit + Gemini 3.1 Flash Live.

## Architecture

- **Primary:** Gemini 3.1 Flash Live (native audio — no separate STT/TTS)
- **Fallback:** Deepgram STT + OpenAI GPT-4o-mini + ElevenLabs TTS (zero Google dependency)
- **Transport:** LiveKit (WebRTC, future SIP/phone)
- **Use Cases:** Pluggable modules — general inquiry, debt counseling, payment support, credit education

## Setup

1. Install dependencies:

```bash
pip install -e ".[dev]"
```

2. Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

3. Run the agent:

```bash
python -m agent.main dev
```

## Project Structure

```
agent/           — core agent framework (entrypoint, session, health, routing)
use_cases/       — pluggable use case modules (add new .py files here)
tools/           — shared tool function stubs (will connect to FREED backend)
config/          — settings and voice configuration
Docs/            — FREED knowledge base PDFs
```

## Adding a New Use Case

Create a new file in `use_cases/`, e.g. `use_cases/my_use_case.py`:

```python
from use_cases.base import UseCase
from tools import ALL_TOOLS

use_case = UseCase(
    name="my_use_case",
    system_prompt="Your instructions here...",
    tools=ALL_TOOLS,
    voice="default",
    guardrails=["List of things the agent must NOT do"],
)
```

Then add the module path to `agent/router.py` in `USE_CASE_MODULES`.

## Running Tests

```bash
pytest tests/ -v
```
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: update README with setup instructions and architecture overview"
```

---

### Task 10: Final Integration Test

- [ ] **Step 1: Run full test suite**

Run: `pytest tests/ -v`
Expected: All tests pass (settings, tools, router, health, session).

- [ ] **Step 2: Verify agent loads without errors**

Run: `python -c "from agent.main import server, router; print(f'Use cases: {router.available_use_cases()}')"`
Expected: `Use cases: ['general_inquiry', 'debt_counseling', 'payment_support', 'credit_education']`

- [ ] **Step 3: Final commit if any fixes were needed**

```bash
git add -A
git commit -m "fix: integration fixes from full test run"
```
