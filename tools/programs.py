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
