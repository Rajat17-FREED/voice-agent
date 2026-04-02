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
