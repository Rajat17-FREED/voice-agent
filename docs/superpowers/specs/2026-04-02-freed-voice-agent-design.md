# FREED Voice Agent — Design Spec

## Overview

A real-time voice agent for FREED (India's debt relief platform) built on LiveKit's agent framework with Gemini 3.1 Flash Live as the primary conversational engine. The system supports multiple pluggable use cases (debt counseling, credit education, payment support, etc.) and includes a fully independent fallback pipeline for resilience.

## Context

FREED helps Indian consumers resolve unsecured debt through structured programs:
- **DEP** (Debt Elimination Program) — accelerated repayment for non-delinquent users
- **DCP** (Debt Consolidation Program) — combines multiple debts into single EMI
- **DRP** (Debt Resolution Program) — negotiated settlements for users in severe hardship
- **Credit Insights** — credit score coaching at Rs.99/month

Customer segments are determined by credit report data: NTC, Others, DEP, DCP Eligible/Ineligible, DRP Eligible/Ineligible.

The voice agent will serve as a front-line interaction channel across these programs. Specific conversational flows will be defined later — this spec covers the infrastructure and extensibility framework.

## Architecture

```
LiveKit Room (WebRTC transport, future SIP/phone)
        |
        v
FREED Voice Agent Worker
  |
  +-- Use Case Router
  |     Selects agent behavior by context (metadata, IVR, phone number)
  |
  +-- Model Provider (configurable)
  |     PRIMARY:  Gemini 3.1 Flash Live RealtimeModel (native audio)
  |     FALLBACK: Deepgram STT + OpenAI GPT-4o-mini + ElevenLabs TTS
  |
  +-- Tool Functions (shared across both modes)
        check_customer_segment, explain_program, get_credit_info,
        check_payment_status, transfer_to_human_agent, log_conversation
```

### Why LiveKit + Gemini Realtime

- **Gemini 3.1 Flash Live** leads benchmarks: 36.1% Audio MultiChallenge (#1), 95.9% Big Bench Audio (#2), 90.8% function calling from audio
- Native audio-in/audio-out eliminates STT/TTS latency hops (~300-400ms total vs ~600-800ms pipeline)
- LiveKit provides room infrastructure: WebRTC, future SIP/phone, recording, scaling
- `livekit-plugins-google` provides `google.realtime.RealtimeModel` — first-class integration

### Why a Fallback Pipeline

- Protects against Google outages with zero Google dependency in fallback
- Uses entirely independent providers: Deepgram (STT) + OpenAI (LLM) + ElevenLabs (TTS)
- Fallback latency (~600-800ms) is acceptable — not identical to primary but no jarring user experience

## Primary Mode: Gemini Realtime

- Model: `gemini-3.1-flash-live-preview` via `google.realtime.RealtimeModel`
- VAD: Silero (voice activity detection)
- Authentication: `GOOGLE_API_KEY` env var (Gemini Developer API)
- Features used: native audio I/O, function calling, barge-in, session context
- 128K context input, 64K token output

## Fallback Mode: Independent Pipeline

| Component | Provider | Why |
|---|---|---|
| STT | Deepgram Nova-2 | ~300ms, streaming, Hindi/English support |
| LLM | OpenAI GPT-4o-mini | Fast inference, streaming, solid function calling |
| TTS | ElevenLabs Turbo v2 | ~200ms, natural voice, streaming |
| VAD | Silero | Same as primary |

Total fallback latency: ~600-800ms.

## Health Check & Fallback Switching

### Monitoring
- Periodic heartbeat every 30 seconds — lightweight ping to Gemini Live API
- Per-request metrics tracked: response latency (p95), error rate (sliding 60s window), connection failures

### Switch to Fallback (ALL must be true)
- Error rate > 50% in last 60 seconds OR 3 consecutive connection failures
- NOT a single transient timeout (those get retried once)

### Switch Back to Primary
- After fallback activates, check primary health every 60 seconds
- Require 3 consecutive healthy pings before switching back
- Only switch between conversations — never mid-call

### Mid-Call Guarantee
A user in an active call stays on whichever engine they started with. Fallback switching only applies to new incoming sessions.

## Use Case Router

Use cases are pluggable Python modules, auto-discovered from the `use_cases/` directory. Each defines its own system prompt, tools, voice, and guardrails.

### Routing Logic
1. Incoming call arrives with context (LiveKit room metadata, participant attributes, phone number)
2. Router extracts use case identifier from context
3. Loads matching use case module
4. Falls back to `general_inquiry` if no match

### Initial Use Cases (stubs)

| Use Case | Purpose |
|---|---|
| `general_inquiry` | Default — answers general FREED questions |
| `debt_counseling` | Guides through DEP/DCP/DRP eligibility |
| `payment_support` | Payment reminders, plan status |
| `credit_education` | Explains credit scores, reports, improvement tips |

### Use Case Interface

Each use case module exports:
- `system_prompt: str` — agent personality, boundaries, domain knowledge
- `tools: list[Callable]` — functions the agent can call
- `voice: str` — voice persona identifier
- `guardrails: list[str]` — things the agent must NOT do

Adding a new use case = adding a new `.py` file in `use_cases/`. No changes to core code.

## Tool Functions

Shared across all use cases and both provider modes. Initially stubs returning mock data — will be wired to FREED backend APIs later.

| Tool | Purpose |
|---|---|
| `check_customer_segment()` | Determine NTC/DEP/DCP/DRP segment from credit data |
| `explain_program(program_name)` | Return DEP/DCP/DRP details for agent to speak |
| `get_credit_info(customer_id)` | Credit score, factors, meaning |
| `check_payment_status(customer_id)` | Upcoming EMIs, payment schedule |
| `transfer_to_human_agent(reason)` | Escalate to live debt counselor |
| `log_conversation(summary)` | Save call summary to CRM |

## Project Structure

```
voice-agent/
├── agent/
│   ├── __init__.py
│   ├── main.py                 — entrypoint, LiveKit agent worker
│   ├── session.py              — AgentSession setup, model selection
│   ├── health.py               — health check & fallback switching
│   ├── router.py               — use case router
│   └── providers/
│       ├── __init__.py
│       ├── gemini_realtime.py  — primary: Gemini RealtimeModel config
│       └── pipeline.py         — fallback: Deepgram + OpenAI + ElevenLabs
├── use_cases/
│   ├── __init__.py
│   ├── base.py                 — base use case class
│   ├── general_inquiry.py
│   ├── debt_counseling.py
│   ├── payment_support.py
│   └── credit_education.py
├── tools/
│   ├── __init__.py
│   ├── customer.py             — check_customer_segment
│   ├── programs.py             — explain_program, eligibility
│   ├── credit.py               — credit info tools
│   └── escalation.py           — transfer to human, logging
├── config/
│   ├── settings.py             — env vars, model configs, thresholds
│   └── voices.py               — voice persona definitions
├── Docs/                       — FREED knowledge base PDFs (existing)
├── pyproject.toml
├── .env.example
└── README.md
```

## Dependencies

```
livekit-agents[google,silero,openai,deepgram,elevenlabs]
python-dotenv
```

Required API keys (in `.env`):
- `LIVEKIT_URL` — LiveKit server URL
- `LIVEKIT_API_KEY` — LiveKit API key
- `LIVEKIT_API_SECRET` — LiveKit API secret
- `GOOGLE_API_KEY` — Gemini API key (primary)
- `OPENAI_API_KEY` — OpenAI API key (fallback LLM)
- `DEEPGRAM_API_KEY` — Deepgram API key (fallback STT)
- `ELEVENLABS_API_KEY` — ElevenLabs API key (fallback TTS)

## What This Spec Does NOT Cover (deferred)

- Specific conversational flows and scripts per use case
- FREED backend API integration (tools are stubs)
- SIP/phone number provisioning
- Call recording and analytics
- Production deployment (Docker, scaling)
- Hindi/multilingual support (Gemini supports it, but prompt engineering is deferred)
