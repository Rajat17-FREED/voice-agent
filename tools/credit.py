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
