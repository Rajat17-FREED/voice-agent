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
