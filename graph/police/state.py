from typing import TypedDict


class PoliceInputState(TypedDict):
    police_report_number: str
    vehicle_registration: str
    incident_date: str
    customer_id: str


class PoliceOutputState(TypedDict):
    report_found: bool
    report_valid: bool
    report_number: str
    incident_type: str
    incident_date: str
    report_date: str
    days_between_incident_and_report: int
    date_gap_acceptable: bool
    reporting_station: str
    station_valid: bool
    officer_name: str
    officer_badge: str
    officer_verified: bool
    findings: str
    report_matches_vehicle: bool
    report_matches_customer: bool
    police_risk_score: int
    police_risk_level: str
    recommendation: str
    findings_list: list[str]
    evidence: list[dict]
    confidence: float
    summary: str
