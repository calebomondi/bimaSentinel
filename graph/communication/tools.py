import json
from langchain_core.tools import tool

from graph.communication.repositories import CommunicationTemplateRepository

_repo = CommunicationTemplateRepository()


@tool
def generate_email(
    recommendation_category: str,
    customer_name: str,
    claim_id: str,
    settlement_amount: float,
    conditions: str,
    actions: str,
    rationale: str,
) -> str:
    """Generate an email notification based on the recommendation category. Selects the correct template and fills in all placeholders."""
    type_map = {
        "AUTO_APPROVE": "approval",
        "CONDITIONAL_APPROVE": "approval",
        "MANUAL_REVIEW": "manual_review",
        "REJECT": "rejection",
    }
    type_ = type_map.get(recommendation_category, "manual_review")
    template = _repo.get_template("email", type_)
    if not template:
        return json.dumps({"error": f"No email template found for {recommendation_category}"})

    body = template["body_template"].format(
        customer_name=customer_name,
        claim_id=claim_id,
        settlement_amount=settlement_amount,
        conditions=conditions,
        actions=actions,
        rationale=rationale,
    )
    subject = template["subject"].format(claim_id=claim_id)

    return json.dumps({
        "channel": "email",
        "type": type_,
        "subject": subject,
        "body": body,
    })


@tool
def generate_sms(
    recommendation_category: str,
    claim_id: str,
    settlement_amount: float,
) -> str:
    """Generate an SMS notification based on the recommendation category. Selects the correct template and fills in placeholders."""
    type_map = {
        "AUTO_APPROVE": "approval",
        "CONDITIONAL_APPROVE": "approval",
        "MANUAL_REVIEW": "manual_review",
        "REJECT": "rejection",
    }
    type_ = type_map.get(recommendation_category, "manual_review")
    template = _repo.get_template("sms", type_)
    if not template:
        return json.dumps({"error": f"No SMS template found for {recommendation_category}"})

    body = template["body_template"].format(
        claim_id=claim_id,
        settlement_amount=settlement_amount,
    )

    return json.dumps({
        "channel": "sms",
        "type": type_,
        "body": body,
    })
