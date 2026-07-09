from typing import TypedDict


class VehicleInputState(TypedDict):
    vehicle_registration: str
    customer_id: str
    policy_number: str


class VehicleOutputState(TypedDict):
    vehicle_verified: bool
    registration_valid: bool
    policy_vehicle_match: bool
    owner_matches: bool
    vehicle_age: int
    market_value: float
    estimated_original_value: float
    depreciation_percentage: float
    previous_claims: int
    previous_accidents: int
    previous_owners: int
    writeoff_history: str
    outstanding_financing: str
    commercial_usage: bool
    high_risk_model: bool
    blacklisted: bool
    stolen: bool
    vehicle_risk_score: int
    vehicle_risk_level: str
    recommendation: str
    findings: list[str]
    evidence: list[dict]
    confidence: float
    summary: str
    make: str
    model: str
    manufacture_year: int
