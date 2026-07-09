from datetime import datetime


def compute_confidence(findings: dict) -> float:
    weights = {
        "blacklist_checked": 15,
        "rules_evaluated": 20,
        "claim_cross_referenced": 15,
        "fraud_patterns_checked": 15,
        "customer_history_reviewed": 15,
        "vehicle_history_reviewed": 10,
        "garage_history_reviewed": 10,
    }

    total = 0
    if findings.get("blacklist_checked"):
        total += weights["blacklist_checked"]
    if findings.get("rules_evaluated"):
        total += weights["rules_evaluated"]
    if findings.get("claim_cross_referenced"):
        total += weights["claim_cross_referenced"]
    if findings.get("fraud_patterns_checked"):
        total += weights["fraud_patterns_checked"]
    if findings.get("customer_history_reviewed"):
        total += weights["customer_history_reviewed"]
    if findings.get("vehicle_history_reviewed"):
        total += weights["vehicle_history_reviewed"]
    if findings.get("garage_history_reviewed"):
        total += weights["garage_history_reviewed"]

    return min(total, 100) / 100.0


def compute_risk_score(data: dict) -> dict:
    score = 0
    findings = []
    evidence = []

    entity_blacklisted = data.get("entity_blacklisted", False)
    total_rule_weight = data.get("total_rule_weight", 0)
    matching_rules_count = data.get("matching_rules_count", 0)
    claim_amount_anomaly = data.get("claim_amount_anomaly", False)
    prior_fraud_cases = data.get("prior_fraud_cases", 0)

    # --- Immediate FAIL conditions ---
    if entity_blacklisted:
        return {
            "risk_score": 100,
            "risk_level": "CRITICAL",
            "recommendation": "FAIL",
            "findings": ["Entity is blacklisted — immediate flag"],
            "evidence": [{"key": "Entity Blacklisted", "value": "Confirmed on blacklist"}],
        }

    if total_rule_weight >= 80:
        return {
            "risk_score": 100,
            "risk_level": "CRITICAL",
            "recommendation": "FAIL",
            "findings": [f"Fraud rule weight total ({total_rule_weight}) exceeds critical threshold of 80"],
            "evidence": [{"key": "Total Rule Weight", "value": str(total_rule_weight)}],
        }

    # --- Rule weight thresholds ---
    if total_rule_weight >= 50:
        score += 40
        findings.append(f"High fraud rule weight: {total_rule_weight}")
        evidence.append({"key": "Total Rule Weight", "value": str(total_rule_weight)})
    elif total_rule_weight >= 25:
        score += 20
        findings.append(f"Moderate fraud rule weight: {total_rule_weight}")
        evidence.append({"key": "Total Rule Weight", "value": str(total_rule_weight)})

    # --- Number of matching rules ---
    if matching_rules_count >= 3:
        score += 20
        findings.append(f"{matching_rules_count} fraud rules matched")
        evidence.append({"key": "Matching Rules", "value": str(matching_rules_count)})

    # --- Claim amount anomaly ---
    if claim_amount_anomaly:
        score += 30
        findings.append("Claim amount significantly exceeds market value")
        evidence.append({"key": "Claim Amount Anomaly", "value": "Yes"})

    # --- Prior confirmed fraud cases ---
    if prior_fraud_cases > 0:
        score += 40
        findings.append(f"{prior_fraud_cases} prior confirmed fraud case(s) on record")
        evidence.append({"key": "Prior Fraud Cases", "value": str(prior_fraud_cases)})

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

    if data.get("entity_blacklisted"):
        findings.append(f"Entity blacklisted: {data.get('blacklist_reason', 'No reason provided')}")
        evidence.append({"key": "Blacklisted", "value": "Yes"})

    if data.get("fraud_cases_found"):
        cases = data["fraud_cases_found"]
        findings.append(f"{len(cases)} prior fraud case(s) found")
        for c in cases:
            evidence.append({"key": f"Fraud Case {c.get('case_id', '')}", "value": c.get("reason", "")})

    if data.get("applicable_rules"):
        rules = data["applicable_rules"]
        findings.append(f"{len(rules)} fraud rule(s) triggered")
        for r in rules:
            evidence.append({"key": f"Rule {r.get('rule_id', '')}", "value": f"{r.get('name', '')} ({r.get('severity', '')})"})

    if data.get("risk_rule_matches"):
        findings.extend(data["risk_rule_matches"])

    return findings, evidence
