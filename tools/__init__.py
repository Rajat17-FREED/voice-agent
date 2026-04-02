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
