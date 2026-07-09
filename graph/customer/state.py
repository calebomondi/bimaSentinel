from typing import TypedDict


class CustomerInputState(TypedDict):
    customer_id: str


class CustomerOutputState(TypedDict):
    customer_found: bool
    full_name: str
    id_number: str
    phone: str
    email: str
    occupation: str
    customer_since: str
    kyc_verified: bool
    license_valid: bool
    license_class: str
    license_expiry_date: str
    claim_count_total: int
    claim_frequency: str
    has_fraud_flag: bool
    fraud_flag_reason: str
    payment_defaults: int
    payment_history: str
    total_premium_paid: float
    customer_risk_score: int
    customer_risk_level: str
    recommendation: str
    findings: list[str]
    evidence: list[dict]
    confidence: float
    summary: str
