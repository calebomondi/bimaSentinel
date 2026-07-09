import json
from datetime import datetime
from langchain_core.tools import tool

from graph.customer.repositories import CustomerRepository

_customer_repo = CustomerRepository()


# ---------------------------------------------------------------------------
# Customer lookup
# ---------------------------------------------------------------------------


@tool
def lookup_customer(customer_id: str) -> str:
    """Look up customer profile by customer ID. Returns full customer details including name, contact, occupation, and KYC status."""
    c = _customer_repo.get_by_customer_id(customer_id)
    if not c:
        return json.dumps({"found": False, "customer_id": customer_id})
    return json.dumps({"found": True, **c})


# ---------------------------------------------------------------------------
# License validity
# ---------------------------------------------------------------------------


@tool
def check_license_validity(customer_id: str) -> str:
    """Check whether a customer's driving license is still valid (not expired). Returns the license class, issue date, and expiry date."""
    c = _customer_repo.get_by_customer_id(customer_id)
    if not c:
        return json.dumps({"found": False, "customer_id": customer_id})
    try:
        expiry = datetime.strptime(c["license_expiry_date"], "%Y-%m-%d")
        valid = expiry > datetime.now()
    except (ValueError, KeyError):
        valid = False
    return json.dumps({
        "customer_id": customer_id,
        "license_number": c.get("license_number", ""),
        "license_class": c.get("license_class", ""),
        "license_issue_date": c.get("license_issue_date", ""),
        "license_expiry_date": c.get("license_expiry_date", ""),
        "valid": valid,
    })


# ---------------------------------------------------------------------------
# Claims history
# ---------------------------------------------------------------------------


@tool
def check_customer_claims(customer_id: str) -> str:
    """Retrieve the total number of insurance claims filed by a customer. Returns the claim count."""
    c = _customer_repo.get_by_customer_id(customer_id)
    if not c:
        return json.dumps({"found": False, "customer_id": customer_id})
    total = c.get("claim_count_total", 0)
    freq = "None"
    if total == 0:
        freq = "None"
    elif total <= 1:
        freq = "Low"
    elif total <= 3:
        freq = "Moderate"
    else:
        freq = "High"
    return json.dumps({
        "customer_id": customer_id,
        "claim_count_total": total,
        "claim_frequency": freq,
    })


# ---------------------------------------------------------------------------
# Payment history
# ---------------------------------------------------------------------------


@tool
def check_payment_history(customer_id: str) -> str:
    """Check a customer's premium payment history. Returns the number of payment defaults and a descriptive history label."""
    c = _customer_repo.get_by_customer_id(customer_id)
    if not c:
        return json.dumps({"found": False, "customer_id": customer_id})
    defaults = c.get("payment_defaults", 0)
    history = "Good"
    if defaults == 0:
        history = "Good"
    elif defaults <= 2:
        history = "Fair"
    else:
        history = "Poor"
    return json.dumps({
        "customer_id": customer_id,
        "payment_defaults": defaults,
        "payment_history": history,
    })


# ---------------------------------------------------------------------------
# Fraud flag
# ---------------------------------------------------------------------------


@tool
def check_fraud_flag(customer_id: str) -> str:
    """Check whether a customer has a fraud flag on their record. Returns whether flagged and the reason."""
    c = _customer_repo.get_by_customer_id(customer_id)
    if not c:
        return json.dumps({"found": False, "customer_id": customer_id})
    return json.dumps({
        "customer_id": customer_id,
        "has_fraud_flag": c.get("fraud_flag", False),
        "fraud_flag_reason": c.get("fraud_flag_reason", ""),
    })


# ---------------------------------------------------------------------------
# KYC status
# ---------------------------------------------------------------------------


@tool
def check_kyc_status(customer_id: str) -> str:
    """Check whether a customer has completed KYC (Know Your Customer) verification."""
    c = _customer_repo.get_by_customer_id(customer_id)
    if not c:
        return json.dumps({"found": False, "customer_id": customer_id})
    return json.dumps({
        "customer_id": customer_id,
        "kyc_verified": c.get("kyc_verified", False),
    })


# ---------------------------------------------------------------------------
# Deterministic risk calculator (callable by the LLM after collecting data)
# ---------------------------------------------------------------------------


@tool
def calculate_customer_risk(
    customer_found: bool = True,
    license_valid: bool = True,
    has_fraud_flag: bool = False,
    payment_defaults: int = 0,
    claim_count_total: int = 0,
    kyc_verified: bool = True,
    customer_tenure_days: int = 365,
) -> str:
    """Calculate the customer risk score, risk level, and recommendation based on all investigation findings. Call this after gathering all data.

    Parameters:
        customer_found: whether the customer was found in the database
        license_valid: whether the customer's driving license is valid
        has_fraud_flag: whether the customer has a fraud flag
        payment_defaults: number of premium payment defaults
        claim_count_total: total number of claims filed by the customer
        kyc_verified: whether KYC verification is complete
        customer_tenure_days: how long the customer has been with the insurer (in days)
    """
    from graph.customer.risk import compute_risk_score

    data = {
        "customer_found": customer_found,
        "license_valid": license_valid,
        "has_fraud_flag": has_fraud_flag,
        "payment_defaults": payment_defaults,
        "claim_count_total": claim_count_total,
        "kyc_verified": kyc_verified,
        "customer_tenure_days": customer_tenure_days,
    }
    result = compute_risk_score(data)
    return json.dumps({
        "risk_score": result["risk_score"],
        "risk_level": result["risk_level"],
        "recommendation": result["recommendation"],
        "findings": result["findings"],
    })
