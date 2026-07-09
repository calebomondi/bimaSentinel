def aggregate_risk(inputs: dict) -> dict:
    """Aggregate all sub-graph risk scores into final score."""
    scores = []
    levels = []
    findings = []
    evidence = []

    agent_fields = [
        ("vehicle", "vehicle_risk_score", "vehicle_risk_level"),
        ("policy", "policy_risk_score", "policy_risk_level"),
        ("customer", "customer_risk_score", "customer_risk_level"),
        ("document", "document_risk_score", "document_risk_level"),
        ("police", "police_risk_score", "police_risk_level"),
        ("damage", "damage_risk_score", "damage_risk_level"),
        ("fraud", "fraud_risk_score", "fraud_risk_level"),
    ]

    for name, score_key, level_key in agent_fields:
        score = inputs.get(score_key, 0)
        level = inputs.get(level_key, "UNKNOWN")
        scores.append(score)
        levels.append(level)
        if level == "CRITICAL":
            findings.append(f"{name.title()}: CRITICAL — overriding")
            evidence.append({"key": f"{name.title()} Risk", "value": "CRITICAL"})

    if "CRITICAL" in levels:
        overall = 100
        level = "CRITICAL"
        rec = "FAIL"
        override = "One or more sub-agents returned CRITICAL risk"
    else:
        weights = {"vehicle": 20, "policy": 15, "customer": 15, "document": 10, "police": 10, "damage": 15, "fraud": 15}
        total_weight = sum(weights.values())
        weighted = sum(scores[i] * list(weights.values())[i] for i in range(len(scores))) / total_weight
        overall = round(weighted)

        if overall >= 61:
            level = "CRITICAL"; rec = "FAIL"; override = ""
        elif overall >= 41:
            level = "HIGH"; rec = "WARNING"; override = ""
        elif overall >= 21:
            level = "MEDIUM"; rec = "PASS"; override = ""
        else:
            level = "LOW"; rec = "PASS"; override = ""

        high_count = sum(1 for l in levels if l == "HIGH")
        if high_count >= 3:
            overall = max(overall, 80)
            level = "CRITICAL"
            rec = "FAIL"
            override = f"{high_count} sub-agents returned HIGH risk — escalated to CRITICAL"

    confidence = min(overall / 100.0 + 0.3, 1.0) if level in ("CRITICAL", "HIGH") else max(0.5, 1.0 - overall / 100.0)
    confidence = round(confidence, 2)

    breakdown = {}
    for name, score_key, level_key in agent_fields:
        breakdown[name] = {"score": inputs.get(score_key, 0), "level": inputs.get(level_key, "UNKNOWN")}

    evidence.append({"key": "Overall Risk Score", "value": str(overall)})
    evidence.append({"key": "Overall Risk Level", "value": level})
    findings.append(f"Overall risk assessment: {level} ({overall}/100)")

    return {
        "overall_risk_score": overall,
        "overall_risk_level": level,
        "recommendation": rec,
        "override_reason": override,
        "confidence": confidence,
        "breakdown": breakdown,
        "findings": findings,
        "evidence": evidence,
        "summary": f"Overall risk: {level} ({overall}/100). Recommendation: {rec}. {override}",
    }
