import operator
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END

from graph.recommendation.state import RecommendationOutputState
from graph.recommendation.risk import generate_recommendation


class RecommendationState(TypedDict):
    # Input keys from risk assessment
    overall_risk_score: int
    overall_risk_level: str
    confidence: float
    override_reason: str
    breakdown: dict

    # Per-agent recommendations
    vehicle_recommendation: str
    policy_recommendation: str
    customer_recommendation: str
    document_recommendation: str
    police_recommendation: str
    damage_recommendation: str
    fraud_recommendation: str

    # Runtime
    messages: Annotated[list, operator.add]

    # Output keys
    final_recommendation: str
    recommendation_category: str
    rationale: str
    settlement_amount: float
    settlement_currency: str
    conditions: list[str]
    actions: list[str]
    findings: list[str]
    evidence: list[dict]
    summary: str


def initialize(state: RecommendationState) -> dict:
    input_data = {
        "overall_risk_score": state.get("overall_risk_score", 0),
        "overall_risk_level": state.get("overall_risk_level", "UNKNOWN"),
        "confidence": state.get("confidence", 0),
        "override_reason": state.get("override_reason", ""),
        "breakdown": state.get("breakdown", {}),
    }
    result = generate_recommendation(input_data)
    return {"messages": [], **result}


builder = StateGraph(RecommendationState, output_schema=RecommendationOutputState)
builder.add_node("initialize", initialize)
builder.add_edge(START, "initialize")
builder.add_edge("initialize", END)

compiled_recommendation = builder.compile()
