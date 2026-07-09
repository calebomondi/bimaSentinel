import json
from langchain_core.tools import tool

from graph.fraud.repositories import (
    FraudCaseRepository,
    FraudRuleRepository,
    EntityBlacklistRepository,
)

_fraud_case_repo = FraudCaseRepository()
_fraud_rule_repo = FraudRuleRepository()
_blacklist_repo = EntityBlacklistRepository()


@tool
def check_entity_blacklist(entity_type: str, entity_id: str) -> str:
    """Check whether a customer, vehicle, or garage is on the fraud blacklist. Returns blacklist status and reason if found."""
    entry = _blacklist_repo.is_blacklisted(entity_id)
    if not entry:
        return json.dumps({
            "blacklisted": False,
            "entity_type": entity_type,
            "entity_id": entity_id,
        })
    return json.dumps({
        "blacklisted": True,
        "entity_type": entry["entity_type"],
        "entity_id": entry["entity_id"],
        "reason": entry["reason"],
        "listed_date": entry["listed_date"],
    })


@tool
def evaluate_fraud_rules(customer_id: str, vehicle_reg: str, policy_number: str) -> str:
    """Evaluate all fraud rules against a claim's context. Returns matching rules, total weight, and match descriptions."""
    all_rules = _fraud_rule_repo.get_all_rules()
    matching = []
    total_weight = 0

    # Check for prior fraud cases on the customer
    customer_cases = _fraud_case_repo.get_by_entity(customer_id, "Customer")
    customer_confirmed = [c for c in customer_cases if c.get("status") == "Confirmed"]

    # Check for vehicle fraud cases
    vehicle_cases = _fraud_case_repo.get_by_entity(vehicle_reg, "Vehicle")
    vehicle_confirmed = [c for c in vehicle_cases if c.get("status") == "Confirmed"]

    # Check for garage linked to policy via vehicle — look up policy's vehicle
    policy_cases = _fraud_case_repo.get_by_entity(policy_number, "Policy")

    for rule in all_rules:
        matched = False
        rule_id = rule["rule_id"]

        # FR-001: Claim filed near policy inception — simulated check
        if rule_id == "FR-001":
            matched = False  # Would check policy start date vs claim date

        # FR-002: Multiple claims same period
        if rule_id == "FR-002":
            if len(customer_cases) + len(vehicle_cases) >= 2:
                matched = True

        # FR-003: Vehicle stolen shortly after cover
        if rule_id == "FR-003":
            matched = False  # Would check theft date vs policy start

        # FR-004: Claim amount anomaly — checked separately in cross_reference_claim
        if rule_id == "FR-004":
            matched = False  # Handled by cross_reference_claim tool

        # FR-005: Recent ownership change
        if rule_id == "FR-005":
            matched = False  # Would check ownership transfer dates

        # FR-006: Witness inconsistency
        if rule_id == "FR-006":
            matched = False  # Would compare witness statements

        # FR-007: Garage linked to fraud
        if rule_id == "FR-007":
            garage_cases = _fraud_case_repo.get_by_entity_type("Garage")
            if any(g.get("status") in ("Confirmed", "Suspected") for g in garage_cases):
                matched = True

        # FR-008: Customer known to fraud unit
        if rule_id == "FR-008":
            if len(customer_confirmed) > 0:
                matched = True

        # FR-009: Vehicle previously written off
        if rule_id == "FR-009":
            if len(vehicle_confirmed) > 0:
                matched = True

        # FR-010: Overnight accident
        if rule_id == "FR-010":
            matched = False  # Would check accident time

        if matched:
            matching.append(rule)
            total_weight += rule["weight"]

    return json.dumps({
        "matching_rules_count": len(matching),
        "total_rule_weight": total_weight,
        "matching_rules": matching,
    })


@tool
def cross_reference_claim(customer_id: str, claim_amount: float, market_value: float) -> str:
    """Cross-reference claim amount against vehicle market value to detect anomalies. Returns whether claim exceeds threshold."""
    anomaly = False
    anomaly_reason = ""
    ratio = 0.0

    if market_value > 0:
        ratio = (claim_amount / market_value) * 100
        if ratio > 150:
            anomaly = True
            anomaly_reason = f"Claim amount ({claim_amount:,.0f}) exceeds market value ({market_value:,.0f}) by {ratio:.0f}% (threshold: 150%)"
        elif ratio > 100:
            anomaly_reason = f"Claim amount ({claim_amount:,.0f}) is close to market value ({market_value:,.0f}) — {ratio:.0f}%"
        else:
            anomaly_reason = f"Claim amount ({claim_amount:,.0f}) is within normal range ({ratio:.0f}% of market value)"

    return json.dumps({
        "claim_amount": claim_amount,
        "market_value": market_value,
        "ratio_pct": round(ratio, 1),
        "anomaly_detected": anomaly,
        "anomaly_reason": anomaly_reason,
    })


@tool
def check_fraud_patterns(vehicle_reg: str) -> str:
    """Check a vehicle for known fraud patterns such as staged accidents, history of suspicious claims, or previous investigations."""
    vehicle_cases = _fraud_case_repo.get_by_entity(vehicle_reg, "Vehicle")
    return json.dumps({
        "registration_number": vehicle_reg,
        "suspicious_activity": len(vehicle_cases) > 0,
        "fraud_cases": vehicle_cases,
        "patterns_found": [c["reason"] for c in vehicle_cases] if vehicle_cases else [],
    })


@tool
def calculate_fraud_risk(
    entity_blacklisted: bool = False,
    matching_rules_count: int = 0,
    total_rule_weight: int = 0,
    claim_amount_anomaly: bool = False,
    prior_fraud_cases: int = 0,
) -> str:
    """Calculate the fraud risk score, risk level, and recommendation based on all fraud investigation findings. Call this after gathering all data.

    Parameters:
        entity_blacklisted: whether any entity is on the fraud blacklist
        matching_rules_count: number of fraud rules that matched
        total_rule_weight: total weight of all matching rules
        claim_amount_anomaly: whether claim amount exceeds market value by >50%
        prior_fraud_cases: number of prior confirmed fraud cases
    """
    from graph.fraud.risk import compute_risk_score

    data = {
        "entity_blacklisted": entity_blacklisted,
        "matching_rules_count": matching_rules_count,
        "total_rule_weight": total_rule_weight,
        "claim_amount_anomaly": claim_amount_anomaly,
        "prior_fraud_cases": prior_fraud_cases,
    }
    result = compute_risk_score(data)
    return json.dumps({
        "risk_score": result["risk_score"],
        "risk_level": result["risk_level"],
        "recommendation": result["recommendation"],
        "findings": result["findings"],
    })
