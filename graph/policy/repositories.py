import json
from pathlib import Path

MOCK_DATA_DIR = Path(__file__).resolve().parent.parent / "mock-data"


class BaseRepository:
    def __init__(self, filename: str):
        self._path = MOCK_DATA_DIR / filename

    def _load(self) -> list | dict:
        return json.loads(self._path.read_text())


class PolicyRepository(BaseRepository):
    def __init__(self):
        super().__init__("policies.json")

    def get_by_policy_number(self, policy_number: str) -> dict | None:
        for p in self._load():
            if p["policy_number"] == policy_number:
                return p
        return None

    def get_by_vehicle(self, reg: str) -> dict | None:
        for p in self._load():
            if p["vehicle_registration"] == reg:
                return p
        return None

    def get_by_customer(self, customer_id: str) -> list[dict]:
        return [p for p in self._load() if p["policy_holder_id"] == customer_id]
