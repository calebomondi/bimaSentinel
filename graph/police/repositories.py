import json
from pathlib import Path

MOCK_DATA_DIR = Path(__file__).resolve().parent.parent / "mock-data"


class BaseRepository:
    def __init__(self, filename: str):
        self._path = MOCK_DATA_DIR / filename

    def _load(self) -> list | dict:
        return json.loads(self._path.read_text())


class PoliceReportRepository(BaseRepository):
    def __init__(self):
        super().__init__("police_reports.json")

    def get_by_report_number(self, report_number: str) -> dict | None:
        for r in self._load():
            if r["report_number"] == report_number:
                return r
        return None

    def get_by_vehicle(self, registration: str) -> list[dict]:
        return [r for r in self._load() if r["registration_number"] == registration]

    def validate_station(self, station_code: str) -> bool:
        from graph.police.repositories import ValidStationRepository
        return ValidStationRepository().is_valid_station(station_code)

    def validate_officer(self, badge: str) -> bool:
        known_badges = {"NPS-4521", "NPS-6732", "NPS-8945", "NPS-2341", "NPS-5678"}
        return badge in known_badges


class ValidStationRepository(BaseRepository):
    def __init__(self):
        super().__init__("valid_stations.json")

    def get_all_stations(self) -> list[dict]:
        return self._load()

    def is_valid_station(self, station_code: str) -> bool:
        for s in self._load():
            if s["station_code"] == station_code:
                return True
        return False
