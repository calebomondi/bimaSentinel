from typing import TypedDict, NotRequired


class AggregatorInputState(TypedDict):
    vehicle_risk_score: NotRequired[int]
    vehicle_risk_level: NotRequired[str]
    policy_risk_score: NotRequired[int]
    policy_risk_level: NotRequired[str]
    customer_risk_score: NotRequired[int]
    customer_risk_level: NotRequired[str]
    document_risk_score: NotRequired[int]
    document_risk_level: NotRequired[str]
    police_risk_score: NotRequired[int]
    police_risk_level: NotRequired[str]
    damage_risk_score: NotRequired[int]
    damage_risk_level: NotRequired[str]
    fraud_risk_score: NotRequired[int]
    fraud_risk_level: NotRequired[str]


class AggregatorOutputState(TypedDict):
    overall_risk_score: int
    overall_risk_level: str
    recommendation: str
    override_reason: str
    confidence: float
    breakdown: dict
    findings: list[str]
    evidence: list[dict]
    summary: str
