import json
from pathlib import Path

MOCK_DATA_DIR = Path(__file__).resolve().parent.parent / "mock-data"


class BaseRepository:
    def __init__(self, filename: str):
        self._path = MOCK_DATA_DIR / filename

    def _load(self) -> list | dict:
        return json.loads(self._path.read_text())


class GarageRepository(BaseRepository):
    def __init__(self):
        super().__init__("garages.json")

    def get_by_id(self, garage_id: str) -> dict | None:
        for g in self._load():
            if g["garage_id"] == garage_id:
                return g
        return None

    def get_all(self) -> list[dict]:
        return self._load()


class RepairCostRepository(BaseRepository):
    def __init__(self):
        super().__init__("repair_costs.json")

    def get_by_vehicle(self, reg: str) -> dict | None:
        for r in self._load():
            if r["registration_number"] == reg:
                return r
        return None

    def get_all_by_vehicle(self, reg: str) -> list[dict]:
        return [r for r in self._load() if r["registration_number"] == reg]
