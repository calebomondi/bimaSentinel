"""Test deterministic components of Vehicle Intelligence Agent (no LLM needed)."""

import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

from langchain_core.messages import ToolMessage

from graph.vehicle.risk import compute_risk_score, compute_confidence, build_findings_and_evidence
from graph.sub_graphs.vehicle_intelligence import _extract_tool_data


def make_tool(name: str, content: dict) -> ToolMessage:
    return ToolMessage(content=json.dumps(content), name=name, tool_call_id="test")


def test_clean_vehicle():
    """KCA 001A — clean, no flags, low risk."""
    msgs = [
        make_tool("validate_registration", {"valid": True}),
        make_tool("lookup_vehicle", {
            "found": True, "make": "Toyota", "model": "Camry",
            "manufacture_year": 2022, "current_market_value": 3200000,
            "vin": "JTDBR42E102345678", "owner_id": "CUS-001"
        }),
        make_tool("lookup_vehicle_owner", {"found": True}),
        make_tool("lookup_vehicle_policy", {"on_policy": True}),
        make_tool("lookup_vehicle_theft_registry", {"reported_stolen": False}),
        make_tool("lookup_vehicle_financing", {"has_financing": False}),
        make_tool("lookup_vehicle_claim_history", {"claim_count": 0}),
        make_tool("lookup_vehicle_accident_history", {"accident_count": 0}),
        make_tool("lookup_vehicle_writeoff_history", {"has_writeoff": False}),
        make_tool("lookup_vehicle_blacklist", {"blacklisted": False}),
        make_tool("lookup_vehicle_ownership_history", {"number_of_owners": 1}),
        make_tool("lookup_vehicle_usage", {"usage_type": "Private"}),
        make_tool("lookup_high_risk_models", {"high_risk": False}),
        make_tool("calculate_vehicle_age", {"vehicle_age": 3}),
        make_tool("calculate_vehicle_depreciation", {
            "found": True, "estimated_original_value": 4000000,
            "current_value": 3200000, "depreciation_percentage": 20.0
        }),
    ]
    data = _extract_tool_data(msgs)
    assert data["vehicle_found"] is True
    assert data["registration_valid"] is True
    assert data["make"] == "Toyota"
    assert data["model"] == "Camry"
    assert data["stolen"] is False
    assert data["blacklisted"] is False
    assert data["previous_claims"] == 0
    assert data["previous_owners"] == 1
    assert data["commercial_usage"] is False

    risk = compute_risk_score(data)
    assert risk["risk_level"] == "LOW"
    assert risk["recommendation"] in ("PASS", "APPROVE")

    # Owner match: customer_id would be CUS-001 (the lookup_vehicle owner_id matches)
    # We set data["owner_matches"] = True via the lookup_vehicle extractor
    conf = compute_confidence({**data, "owner_verified": True})
    assert conf >= 0.8, f"Expected >= 0.8 confidence, got {conf}"

    findings, evidence = build_findings_and_evidence(data)
    assert len(findings) > 0
    print("✅ test_clean_vehicle PASSED")


def test_stolen_vehicle():
    """KBZ 100D — stolen, active loan, high risk."""
    msgs = [
        make_tool("validate_registration", {"valid": True}),
        make_tool("lookup_vehicle", {
            "found": True, "make": "Toyota", "model": "Land Cruiser",
            "manufacture_year": 2024, "current_market_value": 12000000,
            "vin": "JTMHV05J804567890", "owner_id": "CUS-002"
        }),
        make_tool("lookup_vehicle_owner", {"found": True}),
        make_tool("lookup_vehicle_policy", {"on_policy": True}),
        make_tool("lookup_vehicle_theft_registry", {"reported_stolen": True}),
        make_tool("lookup_vehicle_financing", {"has_financing": True, "financing_type": "LOAN"}),
        make_tool("lookup_vehicle_claim_history", {"claim_count": 1}),
        make_tool("lookup_vehicle_accident_history", {"accident_count": 0}),
        make_tool("lookup_vehicle_writeoff_history", {"has_writeoff": False}),
        make_tool("lookup_vehicle_blacklist", {"blacklisted": False}),
        make_tool("lookup_vehicle_ownership_history", {"number_of_owners": 2}),
        make_tool("lookup_vehicle_usage", {"usage_type": "Private"}),
        make_tool("lookup_high_risk_models", {"high_risk": True}),
        make_tool("calculate_vehicle_age", {"vehicle_age": 1}),
        make_tool("calculate_vehicle_depreciation", {
            "found": True, "estimated_original_value": 13000000,
            "current_value": 12000000, "depreciation_percentage": 7.7
        }),
    ]
    data = _extract_tool_data(msgs)
    assert data["stolen"] is True
    assert data["outstanding_financing"] == "LOAN"

    risk = compute_risk_score(data)
    assert risk["risk_level"] == "CRITICAL"
    assert risk["recommendation"] == "FAIL"
    assert any("stolen" in f.lower() for f in risk.get("findings", []))

    conf = compute_confidence({**data, "owner_verified": True})
    print("✅ test_stolen_vehicle PASSED")


def test_writeoff_blacklisted():
    """KCA 003C — salvage write-off + blacklisted."""
    msgs = [
        make_tool("validate_registration", {"valid": True}),
        make_tool("lookup_vehicle", {
            "found": True, "make": "Ford", "model": "Ranger",
            "manufacture_year": 2019, "current_market_value": 2500000,
            "vin": "1FTERX412345678901", "owner_id": "CUS-003"
        }),
        make_tool("lookup_vehicle_owner", {"found": True}),
        make_tool("lookup_vehicle_policy", {"on_policy": True}),
        make_tool("lookup_vehicle_theft_registry", {"reported_stolen": False}),
        make_tool("lookup_vehicle_financing", {"has_financing": False}),
        make_tool("lookup_vehicle_claim_history", {"claim_count": 2}),
        make_tool("lookup_vehicle_accident_history", {"accident_count": 1}),
        make_tool("lookup_vehicle_writeoff_history", {"has_writeoff": True, "writeoff_type": "SALVAGE"}),
        make_tool("lookup_vehicle_blacklist", {"blacklisted": True}),
        make_tool("lookup_vehicle_ownership_history", {"number_of_owners": 3}),
        make_tool("lookup_vehicle_usage", {"usage_type": "Private"}),
        make_tool("lookup_high_risk_models", {"high_risk": False}),
        make_tool("calculate_vehicle_age", {"vehicle_age": 6}),
        make_tool("calculate_vehicle_depreciation", {
            "found": True, "estimated_original_value": 5500000,
            "current_value": 2500000, "depreciation_percentage": 54.5
        }),
    ]
    data = _extract_tool_data(msgs)
    assert data["blacklisted"] is True
    assert data["writeoff_history"] == "SALVAGE"

    risk = compute_risk_score(data)
    assert risk["recommendation"] == "FAIL"
    assert any("blacklisted" in f.lower() for f in risk.get("findings", []))

    conf = compute_confidence({**data, "owner_verified": True})
    print("✅ test_writeoff_blacklisted PASSED")


def test_ridehailing():
    """KBA 300F — commercial ride-hailing, many claims."""
    msgs = [
        make_tool("validate_registration", {"valid": True}),
        make_tool("lookup_vehicle", {  # NO owner_id set — mismatch test
            "found": True, "make": "Subaru", "model": "Impreza",
            "manufacture_year": 2018, "current_market_value": 1800000,
            "vin": "JF2GTAACXK1234567", "owner_id": "CUS-099"
        }),
        make_tool("lookup_vehicle_owner", {"found": True}),
        make_tool("lookup_vehicle_policy", {"on_policy": True}),
        make_tool("lookup_vehicle_theft_registry", {"reported_stolen": False}),
        make_tool("lookup_vehicle_financing", {"has_financing": False}),
        make_tool("lookup_vehicle_claim_history", {"claim_count": 4}),
        make_tool("lookup_vehicle_accident_history", {"accident_count": 2}),
        make_tool("lookup_vehicle_writeoff_history", {"has_writeoff": False}),
        make_tool("lookup_vehicle_blacklist", {"blacklisted": False}),
        make_tool("lookup_vehicle_ownership_history", {"number_of_owners": 2}),
        make_tool("lookup_vehicle_usage", {"usage_type": "Ride Hailing"}),
        make_tool("lookup_high_risk_models", {"high_risk": False}),
        make_tool("calculate_vehicle_age", {"vehicle_age": 7}),
        make_tool("calculate_vehicle_depreciation", {
            "found": True, "estimated_original_value": 3500000,
            "current_value": 1800000, "depreciation_percentage": 48.6
        }),
    ]
    data = _extract_tool_data(msgs)
    assert data["commercial_usage"] is True
    assert data["previous_claims"] == 4

    risk = compute_risk_score(data)
    assert risk["risk_level"] in ("CRITICAL", "HIGH", "MEDIUM"), f"Got {risk['risk_level']}"
    assert risk["recommendation"] in ("FAIL", "WARNING"), f"Got {risk['recommendation']}"

    conf = compute_confidence({**data, "owner_verified": False})
    print("✅ test_ridehailing PASSED")


def test_confidence_scoring():
    """Verify confidence is 0.0–1.0 and varies with data completeness."""
    full_data = {
        "registration_valid": True, "vehicle_found": True, "vin_present": True,
        "policy_match": True, "owner_verified": True, "market_value_available": True,
        "history_available": True, "claims_history": False, "accident_history": False,
        "financing_verified": False, "stolen": False, "blacklisted": False,
        "high_risk_model": False,
    }
    high_conf = compute_confidence(full_data)
    assert 0.8 <= high_conf <= 1.0, f"Expected 0.8–1.0, got {high_conf}"

    sparse_data = {k: False for k in full_data}
    low_conf = compute_confidence(sparse_data)
    assert low_conf < 0.3, f"Expected <0.3, got {low_conf}"

    assert low_conf < high_conf, "Confidence should be higher with more data"
    print("✅ test_confidence_scoring PASSED")


def test_risk_score_rules():
    """Verify risk rules produce correct levels."""
    # Stolen → CRITICAL + FAIL
    r = compute_risk_score({"stolen": True, "blacklisted": False, "writeoff_history": "NONE"})
    assert r["risk_level"] == "CRITICAL"
    assert r["recommendation"] == "FAIL"

    # Blacklisted → CRITICAL + FAIL
    r = compute_risk_score({"stolen": False, "blacklisted": True, "writeoff_history": "NONE"})
    assert r["risk_level"] == "CRITICAL"

    # Clean → LOW + PASS
    r = compute_risk_score({"stolen": False, "blacklisted": False, "writeoff_history": "NONE",
                            "previous_claims": 0, "previous_accidents": 0,
                            "commercial_usage": False, "high_risk_model": False,
                            "previous_owners": 0, "outstanding_financing": "NONE",
                            "owner_matches": True})
    assert r["risk_level"] == "LOW"
    assert r["recommendation"] == "PASS"
    print("✅ test_risk_score_rules PASSED")


if __name__ == "__main__":
    test_clean_vehicle()
    test_stolen_vehicle()
    test_writeoff_blacklisted()
    test_ridehailing()
    test_confidence_scoring()
    test_risk_score_rules()
    print("\n🎯 All deterministic tests PASSED")
