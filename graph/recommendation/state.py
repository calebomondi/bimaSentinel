from typing import TypedDict, NotRequired


class RecommendationInputState(TypedDict):
    overall_risk_score: int
    overall_risk_level: str
    confidence: float
    override_reason: str
    breakdown: dict
    vehicle_recommendation: NotRequired[str]
    policy_recommendation: NotRequired[str]
    customer_recommendation: NotRequired[str]
    document_recommendation: NotRequired[str]
    police_recommendation: NotRequired[str]
    damage_recommendation: NotRequired[str]
    fraud_recommendation: NotRequired[str]


class RecommendationOutputState(TypedDict):
    final_recommendation: str
    recommendation_category: str
    rationale: str
    settlement_amount: float
    settlement_currency: str
    conditions: list[str]
    actions: list[str]
    findings: list[str]
    evidence: list[dict]
    confidence: float
    summary: str
