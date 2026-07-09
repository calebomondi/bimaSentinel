from datetime import datetime


def compute_confidence(data: dict) -> float:
    """Deterministic confidence score based on available data points."""
    weights = {
        "customer_found": 15,
        "kyc_verified": 10,
        "license_checked": 10,
        "claims_history_available": 15,
        "payment_history_available": 10,
        "fraud_check_performed": 15,
        "customer_tenure_known": 10,
        "occupation_known": 5,
        "contact_info_verified": 5,
        "id_verified": 5,
    }

    total = 0
    if data.get("customer_found"):
        total += weights["customer_found"]
    if data.get("kyc_verified") is not None:
        total += weights["kyc_verified"]
    if data.get("license_checked"):
        total += weights["license_checked"]
    if data.get("claims_history_available"):
        total += weights["claims_history_available"]
    if data.get("payment_history_available"):
        total += weights["payment_history_available"]
    if data.get("fraud_check_performed"):
        total += weights["fraud_check_performed"]
    if data.get("customer_tenure_known"):
        total += weights["customer_tenure_known"]
    if data.get("occupation_known"):
        total += weights["occupation_known"]
    if data.get("contact_info_verified"):
        total += weights["contact_info_verified"]
    if data.get("id_verified"):
        total += weights["id_verified"]

    return min(total, 100) / 100.0


def compute_risk_score(data: dict) -> dict:
    """Deterministic risk scoring. Returns (score, level, recommendation)."""
    score = 0
    findings = []
    evidence = []

    # --- Immediate FAIL conditions ---
    if data.get("has_fraud_flag"):
        return {
            "risk_score": 100,
            "risk_level": "CRITICAL",
            "recommendation": "FAIL",
            "findings": ["Customer has a fraud flag — immediate rejection"],
            "evidence": [{"key": "Fraud Flag", "value": data.get("fraud_flag_reason", "Previous fraud case")}],
        }

    if not data.get("customer_found", True):
        score += 50
        findings.append("Customer not found in system")
        evidence.append({"key": "Customer Found", "value": "No"})

    # --- License validity ---
    if not data.get("license_valid", True):
        score += 25
        findings.append("Customer's driving license is expired")
        evidence.append({"key": "License Valid", "value": "No"})

    # --- Claims history ---
    claims = data.get("claim_count_total", 0)
    if claims >= 4:
        score += 30
        findings.append("Very high claims history — potential fraud indicator")
        evidence.append({"key": "Total Claims", "value": str(claims)})
    elif claims >= 3:
        score += 20
        findings.append("Multiple claims filed by this customer")
        evidence.append({"key": "Total Claims", "value": str(claims)})
    elif claims >= 1:
        score += 10
        findings.append(f"Customer has {claims} previous claim(s)")
        evidence.append({"key": "Total Claims", "value": str(claims)})

    # --- Payment defaults ---
    defaults = data.get("payment_defaults", 0)
    if defaults >= 4:
        score += 25
        findings.append("Chronic payment default history")
        evidence.append({"key": "Payment Defaults", "value": str(defaults)})
    elif defaults >= 2:
        score += 15
        findings.append("Multiple payment defaults on record")
        evidence.append({"key": "Payment Defaults", "value": str(defaults)})
    elif defaults >= 1:
        score += 5
        findings.append("Minor payment default history")
        evidence.append({"key": "Payment Defaults", "value": str(defaults)})

    # --- KYC verification ---
    if not data.get("kyc_verified", True):
        score += 15
        findings.append("Customer has not completed KYC verification")
        evidence.append({"key": "KYC Verified", "value": "No"})

    # --- New customer (tenure < 90 days) ---
    tenure = data.get("customer_tenure_days", 365)
    if tenure < 90:
        score += 10
        findings.append("New customer — tenure less than 90 days")
        evidence.append({"key": "Customer Tenure", "value": f"{tenure} days"})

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

    # Customer existence
    if data.get("customer_found"):
        findings.append("Customer found in system")
        evidence.append({"key": "Customer Found", "value": "Yes"})
    else:
        findings.append("Customer not found in system")
        evidence.append({"key": "Customer Found", "value": "No"})

    # Identity
    if data.get("full_name"):
        evidence.append({"key": "Full Name", "value": data["full_name"]})
    if data.get("id_number"):
        evidence.append({"key": "ID Number", "value": data["id_number"]})
    if data.get("phone"):
        evidence.append({"key": "Phone", "value": data["phone"]})
    if data.get("email"):
        evidence.append({"key": "Email", "value": data["email"]})
    if data.get("occupation"):
        evidence.append({"key": "Occupation", "value": data["occupation"]})

    # KYC
    if data.get("kyc_verified") is not None:
        status = "Verified" if data["kyc_verified"] else "Not Verified"
        evidence.append({"key": "KYC Status", "value": status})
        if data["kyc_verified"]:
            findings.append("KYC verification complete")
        else:
            findings.append("KYC verification not completed")

    # License
    if data.get("license_valid") is not None:
        if data["license_valid"]:
            findings.append("Customer holds a valid driving license")
            evidence.append({"key": "License Valid", "value": "Yes"})
        else:
            findings.append("Customer's driving license has expired")
            evidence.append({"key": "License Valid", "value": "No"})
    if data.get("license_class"):
        evidence.append({"key": "License Class", "value": data["license_class"]})
    if data.get("license_expiry_date"):
        evidence.append({"key": "License Expiry Date", "value": data["license_expiry_date"]})

    # Claims
    if data.get("claim_count_total", 0) > 0:
        findings.append(f"Customer has {data['claim_count_total']} previous claim(s)")
        evidence.append({"key": "Total Claims", "value": str(data["claim_count_total"])})
    else:
        findings.append("No previous claims on record")

    # Fraud
    if data.get("has_fraud_flag"):
        findings.append("Fraud flag detected on customer record")
        evidence.append({"key": "Fraud Flag", "value": data.get("fraud_flag_reason", "Flagged")})
    else:
        findings.append("No fraud flags on customer record")

    # Payment history
    defaults = data.get("payment_defaults", 0)
    if defaults > 0:
        findings.append(f"Customer has {defaults} payment default(s)")
        evidence.append({"key": "Payment Defaults", "value": str(defaults)})
    else:
        findings.append("Clean payment history")

    # Tenure
    if data.get("customer_since"):
        evidence.append({"key": "Customer Since", "value": data["customer_since"]})
    if data.get("total_premium_paid", 0) > 0:
        evidence.append({"key": "Total Premium Paid", "value": f"KSh {data['total_premium_paid']:,.0f}"})

    return findings, evidence
