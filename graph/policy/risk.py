from datetime import datetime


def compute_confidence(data: dict) -> float:
    """Deterministic confidence score based on available data points."""
    weights = {
        "policy_found": 20,
        "policy_active": 15,
        "coverage_match": 15,
        "premium_paid": 10,
        "status_verified": 10,
        "coverage_limits_available": 10,
        "exclusions_available": 10,
        "claim_timing_verified": 5,
        "excess_verified": 5,
    }

    total = 0
    if data.get("policy_found"):
        total += weights["policy_found"]
    if data.get("policy_active"):
        total += weights["policy_active"]
    if data.get("coverage_match"):
        total += weights["coverage_match"]
    if data.get("premium_paid"):
        total += weights["premium_paid"]
    if data.get("status_verified"):
        total += weights["status_verified"]
    if data.get("coverage_limits_available"):
        total += weights["coverage_limits_available"]
    if data.get("exclusions_available"):
        total += weights["exclusions_available"]
    if data.get("claim_timing_verified"):
        total += weights["claim_timing_verified"]
    if data.get("excess_verified"):
        total += weights["excess_verified"]

    return min(total, 100) / 100.0


def compute_risk_score(data: dict) -> dict:
    """Deterministic risk scoring. Returns (score, level, recommendation)."""
    score = 0
    findings = []
    evidence = []

    # --- Immediate FAIL conditions ---
    status = data.get("status", "Active")
    if status == "Lapsed":
        return {
            "risk_score": 100,
            "risk_level": "CRITICAL",
            "recommendation": "FAIL",
            "findings": ["Policy has lapsed — no active coverage at time of claim"],
            "evidence": [{"key": "Policy Status", "value": "Lapsed"}],
        }

    if status == "Cancelled":
        return {
            "risk_score": 100,
            "risk_level": "CRITICAL",
            "recommendation": "FAIL",
            "findings": ["Policy has been cancelled — no coverage available"],
            "evidence": [{"key": "Policy Status", "value": "Cancelled"}],
        }

    # --- Policy not found ---
    if not data.get("policy_found", True):
        score += 50
        findings.append("Policy not found in system")
        evidence.append({"key": "Policy Found", "value": "No"})

    # --- Coverage mismatch ---
    if not data.get("coverage_match", True):
        score += 20
        findings.append("Vehicle is not covered under this policy")
        evidence.append({"key": "Coverage Match", "value": "Mismatch"})

    # --- Premium unpaid ---
    if not data.get("premium_paid", True):
        score += 25
        findings.append("Premium payment is outstanding — policy may be at risk")
        evidence.append({"key": "Premium Paid", "value": "No"})

    # --- Claim near start date ---
    if data.get("claim_near_start"):
        score += 20
        findings.append("Claim filed within 30 days of policy start date — possible fraud indicator")
        evidence.append({"key": "Claim Near Start", "value": "Yes"})

    # --- Applicable exclusions ---
    if data.get("has_exclusions"):
        score += 15
        findings.append("Applicable exclusions may affect claim eligibility")
        evidence.append({"key": "Has Exclusions", "value": "Yes"})

    # --- High excess ---
    excess = float(data.get("excess_amount", 0))
    if excess >= 20000:
        score += 10
        findings.append("High policy excess amount — claimant may bear significant cost")
        evidence.append({"key": "Excess Amount", "value": f"KSh {excess:,.0f}"})

    # --- Coverage gap ---
    if data.get("coverage_gap"):
        score += 15
        findings.append("Coverage gap detected between previous and current policy")
        evidence.append({"key": "Coverage Gap", "value": "Yes"})

    # --- Third-party only ---
    if data.get("policy_type") == "Third Party":
        score += 5
        findings.append("Third-party only policy — own damage not covered")
        evidence.append({"key": "Policy Type", "value": "Third Party"})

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
    """Build the comprehensive findings and evidence arrays."""
    findings = []
    evidence = []

    # Policy existence
    if data.get("policy_found"):
        findings.append("Policy found in system")
        evidence.append({"key": "Policy Found", "value": "Yes"})
    else:
        findings.append("Policy not found in system")
        evidence.append({"key": "Policy Found", "value": "No"})

    # Status
    status = data.get("policy_status", "Unknown")
    if status:
        evidence.append({"key": "Policy Status", "value": status})

    # Coverage
    if data.get("coverage_match"):
        findings.append("Vehicle is covered under this policy")
        evidence.append({"key": "Coverage Match", "value": "Yes"})
    else:
        findings.append("Vehicle is NOT covered under this policy")
        evidence.append({"key": "Coverage Match", "value": "No"})

    # Policy type
    ptype = data.get("policy_type", "")
    if ptype:
        evidence.append({"key": "Policy Type", "value": ptype})

    # Insurance company
    company = data.get("insurance_company", "")
    if company:
        evidence.append({"key": "Insurance Company", "value": company})

    # Premium
    if data.get("premium_paid"):
        findings.append("Premium has been paid")
        evidence.append({"key": "Premium Paid", "value": "Yes"})
    else:
        findings.append("Premium has NOT been paid")
        evidence.append({"key": "Premium Paid", "value": "No"})

    if data.get("premium_amount", 0) > 0:
        evidence.append({"key": "Premium Amount", "value": f"KSh {data['premium_amount']:,.0f}"})

    # Excess
    excess = data.get("excess_amount", 0)
    if excess > 0:
        evidence.append({"key": "Excess Amount", "value": f"KSh {excess:,.0f}"})

    # Exclusions
    exclusions = data.get("active_exclusions", [])
    if exclusions:
        evidence.append({"key": "Active Exclusions", "value": ", ".join(exclusions)})

    # Claim timing
    if data.get("claim_near_start"):
        findings.append("Claim was filed near policy start date")

    # Coverage gap
    if data.get("coverage_gap"):
        findings.append("Coverage gap detected")

    # Dates
    if data.get("policy_start_date"):
        evidence.append({"key": "Policy Start Date", "value": data["policy_start_date"]})
    if data.get("policy_end_date"):
        evidence.append({"key": "Policy End Date", "value": data["policy_end_date"]})

    return findings, evidence
