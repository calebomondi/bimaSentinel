import json
from datetime import datetime
from langchain_core.tools import tool

from graph.policy.repositories import PolicyRepository

_policy_repo = PolicyRepository()


# ---------------------------------------------------------------------------
# Policy lookup
# ---------------------------------------------------------------------------


@tool
def lookup_policy(policy_number: str) -> str:
    """Look up insurance policy details by policy number. Returns all policy data including type, dates, premiums, coverage, and exclusions."""
    p = _policy_repo.get_by_policy_number(policy_number)
    if not p:
        return json.dumps({"found": False, "policy_number": policy_number})
    return json.dumps({"found": True, **p})


# ---------------------------------------------------------------------------
# Status validation
# ---------------------------------------------------------------------------


@tool
def validate_policy_status(policy_number: str) -> str:
    """Check whether an insurance policy is Active, Lapsed, or Cancelled. Returns the current status."""
    p = _policy_repo.get_by_policy_number(policy_number)
    if not p:
        return json.dumps({"found": False, "policy_number": policy_number})
    return json.dumps({
        "policy_number": policy_number,
        "status": p["status"],
        "start_date": p["start_date"],
        "end_date": p["end_date"],
    })


# ---------------------------------------------------------------------------
# Coverage check
# ---------------------------------------------------------------------------


@tool
def check_policy_coverage(policy_number: str, vehicle_registration: str) -> str:
    """Verify whether a vehicle registration is covered under a specific policy. Returns coverage match and policy type."""
    p = _policy_repo.get_by_policy_number(policy_number)
    if not p:
        return json.dumps({"found": False, "policy_number": policy_number})
    match = p.get("vehicle_registration", "") == vehicle_registration
    return json.dumps({
        "policy_number": policy_number,
        "vehicle_registration": vehicle_registration,
        "coverage_match": match,
        "policy_type": p["policy_type"],
        "coverage_limits": p.get("coverage_limits", {}),
    })


# ---------------------------------------------------------------------------
# Exclusions
# ---------------------------------------------------------------------------


@tool
def check_policy_exclusions(policy_number: str, claim_type: str = "Collision") -> str:
    """Check what exclusions apply to a policy for a given claim type. Returns the list of applicable exclusions."""
    p = _policy_repo.get_by_policy_number(policy_number)
    if not p:
        return json.dumps({"found": False, "policy_number": policy_number})
    exclusions = p.get("exclusions", [])
    applicable = list(exclusions)
    if claim_type.lower() in ("collision", "accident") and "Intentional damage" in exclusions:
        applicable = [e for e in applicable if e != "Own damage"]
    return json.dumps({
        "policy_number": policy_number,
        "claim_type": claim_type,
        "has_exclusions": len(applicable) > 0,
        "exclusions": applicable,
    })


# ---------------------------------------------------------------------------
# Premium payment
# ---------------------------------------------------------------------------


@tool
def check_policy_payment(policy_number: str) -> str:
    """Check the premium payment status for a policy. Returns whether premium is paid, the amount, and due date."""
    p = _policy_repo.get_by_policy_number(policy_number)
    if not p:
        return json.dumps({"found": False, "policy_number": policy_number})
    return json.dumps({
        "policy_number": policy_number,
        "premium_paid": p["premium_paid"],
        "premium_amount": p["premium_amount"],
        "premium_due_date": p["premium_due_date"],
        "premium_paid_date": p.get("premium_paid_date", ""),
    })


# ---------------------------------------------------------------------------
# Claim timing
# ---------------------------------------------------------------------------


@tool
def check_claim_filing_date(policy_number: str, claim_date: str) -> str:
    """Check whether a claim was filed near the policy start date. Returns the number of days between policy start and claim filing."""
    p = _policy_repo.get_by_policy_number(policy_number)
    if not p:
        return json.dumps({"found": False, "policy_number": policy_number})
    try:
        start = datetime.strptime(p["start_date"], "%Y-%m-%d")
        claim = datetime.strptime(claim_date, "%Y-%m-%d")
        days_diff = (claim - start).days
        near_start = 0 <= days_diff < 30
    except (ValueError, KeyError):
        return json.dumps({
            "policy_number": policy_number,
            "claim_date": claim_date,
            "error": "Invalid date format",
            "near_start": False,
        })
    return json.dumps({
        "policy_number": policy_number,
        "policy_start_date": p["start_date"],
        "claim_date": claim_date,
        "days_from_start": days_diff,
        "near_start": near_start,
    })


# ---------------------------------------------------------------------------
# Policy gap check
# ---------------------------------------------------------------------------


@tool
def check_policy_gap(policy_number: str, customer_id: str) -> str:
    """Check if there is a coverage gap between this policy and the customer's previous policy."""
    p = _policy_repo.get_by_policy_number(policy_number)
    if not p:
        return json.dumps({"found": False, "policy_number": policy_number})
    customer_policies = _policy_repo.get_by_customer(customer_id)
    previous = [cp for cp in customer_policies if cp["policy_number"] != policy_number]
    gap = False
    gap_days = 0
    try:
        current_start = datetime.strptime(p["start_date"], "%Y-%m-%d")
        for prev in previous:
            prev_end = datetime.strptime(prev["end_date"], "%Y-%m-%d")
            diff = (current_start - prev_end).days
            if diff > 1:
                gap = True
                gap_days = max(gap_days, diff)
    except (ValueError, KeyError):
        pass
    return json.dumps({
        "policy_number": policy_number,
        "customer_id": customer_id,
        "has_gap": gap,
        "gap_days": gap_days,
    })


# ---------------------------------------------------------------------------
# Deterministic risk calculator (callable by the LLM after collecting data)
# ---------------------------------------------------------------------------


@tool
def calculate_policy_risk(
    status: str = "Active",
    coverage_match: bool = True,
    premium_paid: bool = True,
    has_exclusions: bool = False,
    claim_near_start: bool = False,
    excess_amount: float = 0,
    coverage_gap: bool = False,
    policy_found: bool = True,
    policy_type: str = "Comprehensive",
) -> str:
    """Calculate the policy risk score, risk level, and recommendation based on all investigation findings. Call this after gathering all data.

    Parameters:
        status: Active, Lapsed, or Cancelled
        coverage_match: whether the vehicle is covered under the policy
        premium_paid: whether the premium has been paid
        has_exclusions: whether applicable exclusions exist
        claim_near_start: whether claim was filed within 30 days of policy start
        excess_amount: the policy excess amount in KSh
        coverage_gap: whether there was a gap in coverage
        policy_found: whether the policy was found in the database
        policy_type: Comprehensive or Third Party
    """
    from graph.policy.risk import compute_risk_score

    data = {
        "status": status,
        "coverage_match": coverage_match,
        "premium_paid": premium_paid,
        "has_exclusions": has_exclusions,
        "claim_near_start": claim_near_start,
        "excess_amount": excess_amount,
        "coverage_gap": coverage_gap,
        "policy_found": policy_found,
        "policy_type": policy_type,
    }
    result = compute_risk_score(data)
    return json.dumps({
        "risk_score": result["risk_score"],
        "risk_level": result["risk_level"],
        "recommendation": result["recommendation"],
        "findings": result["findings"],
    })
