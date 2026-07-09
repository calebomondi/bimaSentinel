from typing import TypedDict


class FraudInputState(TypedDict):
    customer_id: str
    vehicle_registration: str
    policy_number: str
    claim_amount: float
    market_value: float


class FraudOutputState(TypedDict):
    entity_blacklisted: bool
    blacklist_reason: str
    fraud_cases_found: list[dict]
    applicable_rules: list[dict]
    risk_rule_matches: list[str]
    total_rule_weight: int
    fraud_risk_score: int
    fraud_risk_level: str
    recommendation: str
    findings: list[str]
    evidence: list[dict]
    confidence: float
    summary: str
