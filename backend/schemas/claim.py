from typing import Any

from pydantic import BaseModel, Field


class ClaimCreate(BaseModel):
    vehicle_registration: str
    customer_id: str
    policy_number: str
    documents_submitted: list[str] = Field(default_factory=list)
    police_report_number: str = ""
    incident_date: str = ""
    damage_description: str = ""
    claim_amount: float = 0.0
    customer_name: str = ""
    customer_email: str = ""
    customer_phone: str = ""


class ClaimResponse(BaseModel):
    id: str
    status: str
    vehicle_registration: str
    customer_id: str
    policy_number: str
    incident_date: str
    claim_amount: float
    customer_name: str
    customer_email: str
    customer_phone: str

    overall_risk_score: int
    overall_risk_level: str
    final_recommendation: str
    recommendation_category: str
    rationale: str
    settlement_amount: float
    breakdown: dict[str, Any]
    findings: list[str]
    evidence: list[dict[str, Any]]

    human_decision: str | None
    human_decision_notes: str

    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class ClaimListSummary(BaseModel):
    id: str
    status: str
    customer_name: str
    vehicle_registration: str
    overall_risk_level: str
    final_recommendation: str
    recommendation_category: str
    settlement_amount: float
    human_decision: str | None
    created_at: str

    model_config = {"from_attributes": True}


class DecisionCreate(BaseModel):
    decision: str = Field(..., pattern=r"^(APPROVE|REJECT|CONDITIONAL)$")
    notes: str = ""
