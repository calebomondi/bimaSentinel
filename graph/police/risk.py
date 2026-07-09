from datetime import datetime


def compute_police_risk(data: dict) -> dict:
    """Deterministic risk scoring for police report verification. Returns (score, level, recommendation, findings, evidence)."""
    score = 0
    findings = []
    evidence = []

    # --- Immediate FAIL conditions ---
    if not data.get("report_found", False):
        return {
            "risk_score": 100,
            "risk_level": "CRITICAL",
            "recommendation": "FAIL",
            "findings": ["Police report not found in database"],
            "evidence": [{"key": "Report Found", "value": "No"}],
        }

    if not data.get("report_valid", False):
        return {
            "risk_score": 100,
            "risk_level": "CRITICAL",
            "recommendation": "FAIL",
            "findings": ["Police report carries Invalid status"],
            "evidence": [{"key": "Report Status", "value": "Invalid"}],
        }

    # --- Date gap ---
    date_gap = data.get("days_between_incident_and_report", 0)
    if date_gap > 30:
        score += 40
        findings.append(f"Excessive delay in reporting incident: {date_gap} days")
        evidence.append({"key": "Reporting Delay", "value": f"{date_gap} days"})
    elif date_gap > 14:
        score += 25
        findings.append(f"Significant delay in reporting incident: {date_gap} days")
        evidence.append({"key": "Reporting Delay", "value": f"{date_gap} days"})

    # --- Invalid station ---
    if not data.get("station_valid", True):
        score += 20
        findings.append("Reporting station is not a recognised police station")
        evidence.append({"key": "Station Valid", "value": "No"})

    # --- Officer not verified ---
    if not data.get("officer_verified", True):
        score += 15
        findings.append("Officer badge could not be verified against known NPS records")
        evidence.append({"key": "Officer Verified", "value": "No"})

    # --- Vehicle mismatch ---
    if not data.get("report_matches_vehicle", True):
        score += 30
        findings.append("Police report references a different vehicle from the claim")
        evidence.append({"key": "Vehicle Match", "value": "Mismatch"})

    # --- Customer mismatch ---
    if not data.get("report_matches_customer", True):
        score += 25
        findings.append("Police reporter does not match the claimant filing this claim")
        evidence.append({"key": "Customer Match", "value": "Mismatch"})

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


def compute_confidence(data: dict) -> float:
    weights = {
        "report_found": 20,
        "report_valid": 20,
        "date_gap_acceptable": 10,
        "station_valid": 10,
        "officer_verified": 10,
        "report_matches_vehicle": 15,
        "report_matches_customer": 15,
    }

    total = 0
    if data.get("report_found"):
        total += weights["report_found"]
    if data.get("report_valid"):
        total += weights["report_valid"]
    if data.get("date_gap_acceptable"):
        total += weights["date_gap_acceptable"]
    if data.get("station_valid"):
        total += weights["station_valid"]
    if data.get("officer_verified"):
        total += weights["officer_verified"]
    if data.get("report_matches_vehicle"):
        total += weights["report_matches_vehicle"]
    if data.get("report_matches_customer"):
        total += weights["report_matches_customer"]

    return min(total, 100) / 100.0


def build_findings_and_evidence(data: dict) -> tuple[list[str], list[dict]]:
    findings = []
    evidence = []

    if data.get("report_found"):
        findings.append(f"Police report {data.get('report_number', 'Unknown')} found")
        evidence.append({"key": "Report Number", "value": data.get("report_number", "Unknown")})
    else:
        findings.append("Police report not found")

    if data.get("report_valid"):
        findings.append("Report status is Valid")
    else:
        findings.append("Report status is Invalid")

    if data.get("incident_type"):
        evidence.append({"key": "Incident Type", "value": data["incident_type"]})

    if data.get("incident_date"):
        evidence.append({"key": "Incident Date", "value": data["incident_date"]})

    if data.get("report_date"):
        evidence.append({"key": "Report Date", "value": data["report_date"]})

    gap = data.get("days_between_incident_and_report", 0)
    if gap > 0:
        evidence.append({"key": "Reporting Delay", "value": f"{gap} days"})

    if data.get("station_valid"):
        findings.append(f"Reporting station {data.get('reporting_station', '')} is valid")
    else:
        findings.append(f"Reporting station {data.get('reporting_station', '')} is NOT recognised")

    if data.get("officer_verified"):
        findings.append(f"Officer {data.get('officer_name', '')} (Badge: {data.get('officer_badge', '')}) is verified")
        evidence.append({"key": "Officer", "value": f"{data.get('officer_name', '')} ({data.get('officer_badge', '')})"})
    else:
        findings.append(f"Officer badge {data.get('officer_badge', '')} could not be verified")

    if data.get("report_matches_vehicle"):
        findings.append("Report references the correct vehicle")
    else:
        findings.append("Report vehicle mismatch detected")

    if data.get("report_matches_customer"):
        findings.append("Report matches the claimant")
    else:
        findings.append("Report reporter does not match claimant")

    if data.get("findings"):
        evidence.append({"key": "Police Findings", "value": data["findings"]})

    return findings, evidence
