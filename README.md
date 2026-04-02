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
