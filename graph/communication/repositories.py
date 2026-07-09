import json
from pathlib import Path

MOCK_DATA_DIR = Path(__file__).resolve().parent.parent / "mock-data"


class CommunicationTemplateRepository:
    def __init__(self):
        self._path = MOCK_DATA_DIR / "communication_templates.json"

    def _load(self) -> list[dict]:
        return json.loads(self._path.read_text()).get("templates", [])

    def get_template(self, channel: str, type_: str) -> dict | None:
        for t in self._load():
            if t["channel"] == channel and t["type"] == type_:
                return t
        return None

    def get_all_by_channel(self, channel: str) -> list[dict]:
        return [t for t in self._load() if t["channel"] == channel]
