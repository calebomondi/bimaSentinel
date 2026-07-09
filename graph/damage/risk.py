from datetime import datetime


def compute_confidence(findings: dict) -> float:
    weights = {
        "repair_estimate_found": 20,
        "garage_identified": 15,
        "severity_assessed": 15,
        "vehicle_value_known": 15,
        "parts_identified": 10,
        "multiple_quotes_available": 10,
        "prior_damage_checked": 10,
        "accreditation_verified": 5,
    }

    total = 0
    if findings.get("repair_estimate_found"):
        total += weights["repair_estimate_found"]
    if findings.get("garage_identified"):
        total += weights["garage_identified"]
    if findings.get("severity_assessed"):
        total += weights["severity_assessed"]
    if findings.get("vehicle_value_known"):
        total += weights["vehicle_value_known"]
    if findings.get("parts_identified"):
        total += weights["parts_identified"]
    if findings.get("multiple_quotes_available"):
        total += weights["multiple_quotes_available"]
    if findings.get("prior_damage_checked"):
        total += weights["prior_damage_checked"]
    if findings.get("accreditation_verified"):
        total += weights["accreditation_verified"]

    return min(total, 100) / 100.0


def compute_risk_score(data: dict) -> dict:
    score = 0
    findings = []
    evidence = []

    severity = data.get("severity", "Unknown")
    is_total_loss = data.get("is_total_loss", False)
    ratio = data.get("repair_to_value_ratio", 0.0)
    accreditation = data.get("garage_accreditation", "")
    quote_variance = data.get("quote_variance_pct", 0.0)
    has_prior = data.get("has_prior_unrepaired_damage", False)

    # --- Immediate FAIL conditions ---
    if is_total_loss:
        return {
            "risk_score": 100,
            "risk_level": "CRITICAL",
            "recommendation": "FAIL",
            "findings": ["Total Loss — vehicle declared beyond economical repair"],
            "evidence": [{"key": "Total Loss", "value": "Declared total loss"}],
        }

    # --- Severity ---
    if severity == "Severe":
        score += 35
        findings.append("Severe damage assessed")
        evidence.append({"key": "Damage Severity", "value": "Severe"})
    elif severity == "Moderate":
        score += 15
        findings.append("Moderate damage assessed")

    # --- Repair-to-value ratio ---
    if ratio > 70:
        return {
            "risk_score": 100,
            "risk_level": "CRITICAL",
            "recommendation": "FAIL",
            "findings": [f"Repair-to-value ratio {ratio:.1f}% exceeds 70% threshold — economical total loss"],
            "evidence": [{"key": "Repair-to-Value Ratio", "value": f"{ratio:.1f}%"}],
        }
    elif ratio > 50:
        score += 30
        findings.append(f"Repair cost {ratio:.1f}% of vehicle value — high ratio")
        evidence.append({"key": "Repair-to-Value Ratio", "value": f"{ratio:.1f}%"})

    # --- Garage accreditation ---
    if not accreditation:
        score += 15
        findings.append("Garage has no accreditation")
        evidence.append({"key": "Garage Accreditation", "value": "None"})

    # --- Quote variance ---
    if quote_variance > 20:
        score += 15
        findings.append(f"Quote variance of {quote_variance:.1f}% between garages")
        evidence.append({"key": "Quote Variance", "value": f"{quote_variance:.1f}%"})

    # --- Prior unrepaired damage ---
    if has_prior:
        score += 20
        findings.append("Vehicle has prior unrepaired damage")
        evidence.append({"key": "Prior Unrepaired Damage", "value": "Yes"})

    # --- Determine level and recommendation ---
    if score >= 61:
        level = "CRITICAL"
        recommendation = "FAIL"
    elif score >= 41:
        level = "HIGH"
        recommendation = "WARNING"
    elif score >= 21:
        level = "MEDIUM"
        recommendation = "PASS"
    else:
        level = "LOW"
        recommendation = "PASS"

    return {
        "risk_score": score,
        "risk_level": level,
        "recommendation": recommendation,
        "findings": findings,
        "evidence": evidence,
    }


def build_findings_and_evidence(data: dict) -> tuple[list[str], list[dict]]:
    findings = []
    evidence = []

    if data.get("severity"):
        findings.append(f"Damage severity: {data['severity']}")
        evidence.append({"key": "Severity", "value": data["severity"]})

    if data.get("estimated_repair_cost", 0) > 0:
        evidence.append({"key": "Estimated Repair Cost", "value": f"KSh {data['estimated_repair_cost']:,.0f}"})

    if data.get("vehicle_market_value", 0) > 0:
        evidence.append({"key": "Vehicle Market Value", "value": f"KSh {data['vehicle_market_value']:,.0f}"})

    if data.get("repair_to_value_ratio", 0) > 0:
        evidence.append({"key": "Repair-to-Value Ratio", "value": f"{data['repair_to_value_ratio']:.1f}%"})

    if data.get("is_total_loss"):
        findings.append("Vehicle declared total loss")
        evidence.append({"key": "Total Loss", "value": "Yes"})

    if data.get("repair_time_days", 0) > 0:
        evidence.append({"key": "Estimated Repair Time", "value": f"{data['repair_time_days']} days"})

    if data.get("parts_required"):
        evidence.append({"key": "Parts Required", "value": ", ".join(data["parts_required"])})

    if data.get("garage_name"):
        evidence.append({"key": "Assigned Garage", "value": data["garage_name"]})
        if data.get("garage_accreditation"):
            evidence.append({"key": "Garage Accreditation", "value": data["garage_accreditation"]})

    if data.get("multiple_quotes"):
        findings.append("Multiple garage quotes obtained")
        evidence.append({"key": "Multiple Quotes", "value": "Yes"})

    if data.get("has_prior_unrepaired_damage"):
        findings.append("Prior unrepaired damage detected")
        evidence.append({"key": "Prior Unrepaired Damage", "value": "Yes"})

    return findings, evidence
