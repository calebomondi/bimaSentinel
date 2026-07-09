from typing import TypedDict


class CommunicationInputState(TypedDict):
    customer_id: str
    claim_id: str
    customer_name: str
    customer_phone: str
    customer_email: str
    final_recommendation: str
    recommendation_category: str
    rationale: str
    settlement_amount: float
    conditions: list[str]
    actions: list[str]
    vehicle_registration: str


class CommunicationOutputState(TypedDict):
    email_subject: str
    email_body: str
    sms_body: str
    send_email: bool
    send_sms: bool
    channels: list[str]
    summary: str
