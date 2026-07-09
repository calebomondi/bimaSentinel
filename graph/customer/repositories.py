import json
from pathlib import Path

MOCK_DATA_DIR = Path(__file__).resolve().parent.parent / "mock-data"


class BaseRepository:
    def __init__(self, filename: str):
        self._path = MOCK_DATA_DIR / filename

    def _load(self) -> list | dict:
        return json.loads(self._path.read_text())


class CustomerRepository(BaseRepository):
    def __init__(self):
        super().__init__("customers.json")

    def get_by_customer_id(self, customer_id: str) -> dict | None:
        for c in self._load():
            if c["customer_id"] == customer_id:
                return c
        return None

    def get_by_id_number(self, id_number: str) -> dict | None:
        for c in self._load():
            if c["id_number"] == id_number:
                return c
        return None
