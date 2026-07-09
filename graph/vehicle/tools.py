import json
import re
from datetime import datetime
from langchain_core.tools import tool

from graph.vehicle.repositories import (
    VehicleRepository,
    VehicleClaimRepository,
    VehicleAccidentRepository,
    VehicleWriteoffRepository,
    VehicleBlacklistRepository,
    VehicleFinancingRepository,
    VehicleOwnershipRepository,
    VehicleUsageRepository,
    VehicleTheftRepository,
    VehicleMarketValueRepository,
    HighRiskModelRepository,
    PolicyVehicleRepository,
)

_vehicle_repo = VehicleRepository()
_claim_repo = VehicleClaimRepository()
_accident_repo = VehicleAccidentRepository()
_writeoff_repo = VehicleWriteoffRepository()
_blacklist_repo = VehicleBlacklistRepository()
_financing_repo = VehicleFinancingRepository()
_ownership_repo = VehicleOwnershipRepository()
_usage_repo = VehicleUsageRepository()
_theft_repo = VehicleTheftRepository()
_market_value_repo = VehicleMarketValueRepository()
_high_risk_repo = HighRiskModelRepository()
_policy_vehicle_repo = PolicyVehicleRepository()


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

_REGISTRATION_PATTERN = re.compile(r"^[A-Z]{2,3}\s\d{3}[A-Z]{1,2}$")


@tool
def validate_registration(registration_number: str) -> str:
    """Validate the format of a Kenyan vehicle registration number. Returns whether format is valid and expected pattern."""
    valid = bool(_REGISTRATION_PATTERN.match(registration_number.strip()))
    return json.dumps({
        "registration_number": registration_number,
        "valid": valid,
        "expected_format": "KAA 000A (letters, space, 3 digits, 1-2 letters)",
    })


# ---------------------------------------------------------------------------
# Vehicle master data
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle(registration_number: str) -> str:
    """Look up vehicle master details by registration number. Returns make, model, year, VIN, body type, fuel, transmission, colour, engine capacity, and current market value."""
    v = _vehicle_repo.get_by_registration(registration_number)
    if not v:
        return json.dumps({"found": False, "registration_number": registration_number})
    return json.dumps({"found": True, **v})


# ---------------------------------------------------------------------------
# Owner verification
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_owner(registration_number: str) -> str:
    """Look up the registered owner of a vehicle. Returns owner ID and whether they are the current registered owner."""
    v = _vehicle_repo.get_by_registration(registration_number)
    if not v:
        return json.dumps({"found": False, "registration_number": registration_number})
    return json.dumps({
        "found": True,
        "registration_number": registration_number,
        "owner_id": v["owner_id"],
    })


# ---------------------------------------------------------------------------
# Policy verification
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_policy(registration_number: str, policy_number: str) -> str:
    """Verify whether a vehicle is covered by a specific insurance policy. Returns match status."""
    on_policy = _policy_vehicle_repo.vehicle_on_policy(policy_number, registration_number)
    v = _vehicle_repo.get_by_registration(registration_number)
    return json.dumps({
        "registration_number": registration_number,
        "policy_number": policy_number,
        "on_policy": on_policy,
        "policy_holder_id": v["owner_id"] if v else None,
    })


# ---------------------------------------------------------------------------
# Claims history
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_claim_history(registration_number: str) -> str:
    """Retrieve the insurance claim history for a vehicle. Returns number of claims and each claim's details."""
    claims = _claim_repo.get_by_vehicle(registration_number)
    return json.dumps({
        "registration_number": registration_number,
        "claim_count": len(claims),
        "claims": claims,
    })


# ---------------------------------------------------------------------------
# Accident history
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_accident_history(registration_number: str) -> str:
    """Retrieve the accident history for a vehicle. Returns number of accidents and each accident's details."""
    accidents = _accident_repo.get_by_vehicle(registration_number)
    return json.dumps({
        "registration_number": registration_number,
        "accident_count": len(accidents),
        "accidents": accidents,
    })


# ---------------------------------------------------------------------------
# Write-off history
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_writeoff_history(registration_number: str) -> str:
    """Check whether a vehicle has been previously declared a write-off (total loss or salvage). Returns write-off type if any."""
    w = _writeoff_repo.get_by_vehicle(registration_number)
    if not w:
        return json.dumps({
            "registration_number": registration_number,
            "has_writeoff": False,
            "writeoff_type": "NONE",
        })
    return json.dumps({
        "registration_number": registration_number,
        "has_writeoff": True,
        **w,
    })


# ---------------------------------------------------------------------------
# Financing / outstanding loan
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_financing(registration_number: str) -> str:
    """Check for outstanding financing on a vehicle. Returns loan, lease, or hire-purchase details."""
    f = _financing_repo.get_by_vehicle(registration_number)
    if not f:
        return json.dumps({
            "registration_number": registration_number,
            "has_financing": False,
            "financing_type": "NONE",
        })
    return json.dumps({
        "registration_number": registration_number,
        "has_financing": True,
        **f,
    })


# ---------------------------------------------------------------------------
# Ownership history
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_ownership_history(registration_number: str) -> str:
    """Retrieve the ownership history for a vehicle. Returns number of previous owners, transfer details, and flags for recent/frequent transfers."""
    transfers = _ownership_repo.get_by_vehicle(registration_number)
    recent_transfer = False
    if transfers:
        try:
            latest = max(datetime.strptime(t["transfer_date"], "%Y-%m-%d") for t in transfers)
            recent_transfer = (datetime.now() - latest).days < 90
        except (ValueError, KeyError):
            pass
    frequent_transfers = _ownership_repo.has_frequent_transfers(registration_number)
    return json.dumps({
        "registration_number": registration_number,
        "number_of_owners": len(transfers),
        "transfers": transfers,
        "recent_transfer": recent_transfer,
        "frequent_transfers": frequent_transfers,
    })


# ---------------------------------------------------------------------------
# Usage / commercial check
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_usage(registration_number: str) -> str:
    """Check the declared usage of a vehicle. Returns Private, Ride Hailing, Commercial, Taxi, Delivery, or other."""
    u = _usage_repo.get_by_vehicle(registration_number)
    if not u:
        return json.dumps({
            "registration_number": registration_number,
            "usage_type": "Unknown",
        })
    return json.dumps({
        "registration_number": registration_number,
        **u,
    })


# ---------------------------------------------------------------------------
# Theft registry
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_theft_registry(registration_number: str) -> str:
    """Check whether a vehicle has been reported stolen. Returns theft report if found."""
    t = _theft_repo.get_by_vehicle(registration_number)
    if not t:
        return json.dumps({
            "registration_number": registration_number,
            "reported_stolen": False,
        })
    return json.dumps({
        "registration_number": registration_number,
        **t,
    })


# ---------------------------------------------------------------------------
# Blacklist
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_blacklist(vin: str = "", registration_number: str = "") -> str:
    """Check whether a vehicle's VIN or registration number appears on the internal fraud blacklist."""
    entry = _blacklist_repo.is_blacklisted(vin=vin, reg=registration_number)
    if not entry:
        return json.dumps({
            "blacklisted": False,
            "vin": vin,
            "registration_number": registration_number,
        })
    return json.dumps({
        "blacklisted": True,
        **entry,
    })


# ---------------------------------------------------------------------------
# Market value
# ---------------------------------------------------------------------------


@tool
def lookup_vehicle_market_value(make: str, model: str, year: int) -> str:
    """Look up the original and current market value for a vehicle make, model, and year. Returns depreciation information."""
    m = _market_value_repo.get_by_make_model(make, model, year)
    if not m:
        return json.dumps({"found": False, "make": make, "model": model, "year": year})
    return json.dumps({"found": True, **m})


# ---------------------------------------------------------------------------
# High-risk model check
# ---------------------------------------------------------------------------


@tool
def lookup_high_risk_models(make: str, model: str) -> str:
    """Check whether a vehicle make and model is classified as high-risk for theft or fraud."""
    h = _high_risk_repo.is_high_risk(make, model)
    if not h:
        return json.dumps({"high_risk": False, "make": make, "model": model})
    return json.dumps({"high_risk": True, **h})


# ---------------------------------------------------------------------------
# Vehicle age
# ---------------------------------------------------------------------------


@tool
def calculate_vehicle_age(manufacture_year: int) -> str:
    """Calculate the age of a vehicle in years based on its manufacture year."""
    age = datetime.now().year - manufacture_year
    return json.dumps({"manufacture_year": manufacture_year, "vehicle_age": max(0, age)})


# ---------------------------------------------------------------------------
# Depreciation
# ---------------------------------------------------------------------------


@tool
def calculate_vehicle_depreciation(make: str, model: str, year: int) -> str:
    """Calculate the estimated depreciation for a vehicle. Returns original value, current value, and depreciation percentage."""
    m = _market_value_repo.get_by_make_model(make, model, year)
    if not m:
        return json.dumps({"found": False, "make": make, "model": model, "year": year})
    dep_pct = ((m["original_value"] - m["current_value"]) / m["original_value"]) * 100
    return json.dumps({
        "found": True,
        "make": make,
        "model": model,
        "year": year,
        "estimated_original_value": m["original_value"],
        "current_value": m["current_value"],
        "depreciation_percentage": round(dep_pct, 1),
    })


# ---------------------------------------------------------------------------
# Deterministic risk calculator (callable by the LLM after collecting data)
# ---------------------------------------------------------------------------


@tool
def calculate_vehicle_risk(
    stolen: bool = False,
    blacklisted: bool = False,
    writeoff_history: str = "NONE",
    previous_owners: int = 0,
    commercial_usage: bool = False,
    high_risk_model: bool = False,
    outstanding_financing: str = "NONE",
    previous_claims: int = 0,
    previous_accidents: int = 0,
    owner_matches: bool = True,
) -> str:
    """Calculate the vehicle risk score, risk level, and recommendation based on all investigation findings. Call this after gathering all data.

    Parameters:
        stolen: whether the vehicle is reported stolen
        blacklisted: whether the vehicle is on the fraud blacklist
        writeoff_history: NONE, SALVAGE, TOTAL_LOSS, or WRITE_OFF
        previous_owners: number of previous ownership transfers
        commercial_usage: whether vehicle is used commercially
        high_risk_model: whether vehicle is a high-theft model
        outstanding_financing: NONE, LOAN, LEASE, or HIRE_PURCHASE
        previous_claims: number of previous insurance claims
        previous_accidents: number of previous accidents
        owner_matches: whether the claimant matches the registered owner
    """
    from graph.vehicle.risk import compute_risk_score

    data = {
        "stolen": stolen,
        "blacklisted": blacklisted,
        "writeoff_history": writeoff_history,
        "previous_owners": previous_owners,
        "commercial_usage": commercial_usage,
        "high_risk_model": high_risk_model,
        "outstanding_financing": outstanding_financing,
        "previous_claims": previous_claims,
        "previous_accidents": previous_accidents,
        "owner_matches": owner_matches,
    }
    result = compute_risk_score(data)
    return json.dumps({
        "risk_score": result["risk_score"],
        "risk_level": result["risk_level"],
        "recommendation": result["recommendation"],
        "findings": result["findings"],
    })
