from typing import TypedDict


class DamageInputState(TypedDict):
    vehicle_registration: str
    market_value: float
    damage_description: str


class DamageOutputState(TypedDict):
    damage_assessed: bool
    severity: str
    estimated_repair_cost: float
    vehicle_market_value: float
    repair_to_value_ratio: float
    is_total_loss: bool
    repair_time_days: int
    parts_required: list[str]
    garage_name: str
    garage_accreditation: str
    multiple_quotes: bool
    quote_variance_pct: float
    has_prior_unrepaired_damage: bool
    damage_risk_score: int
    damage_risk_level: str
    recommendation: str
    findings: list[str]
    evidence: list[dict]
    confidence: float
    summary: str
