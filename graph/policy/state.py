from typing import TypedDict


class PolicyInputState(TypedDict):
    policy_number: str
    customer_id: str
    vehicle_registration: str


class PolicyOutputState(TypedDict):
    policy_found: bool
    policy_type: str
    policy_status: str
    insurance_company: str
    coverage_match: bool
    policy_active: bool
    premium_paid: bool
    premium_amount: float
    excess_amount: float
    active_exclusions: list[str]
    coverage_limits: dict
    policy_start_date: str
    policy_end_date: str
    claim_filing_date: str
    claim_near_start: bool
    coverage_gap: bool
    policy_risk_score: int
    policy_risk_level: str
    recommendation: str
    findings: list[str]
    evidence: list[dict]
    confidence: float
    summary: str
