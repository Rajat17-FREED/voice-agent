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
