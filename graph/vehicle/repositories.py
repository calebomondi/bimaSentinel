import json
from pathlib import Path
from datetime import datetime

MOCK_DATA_DIR = Path(__file__).resolve().parent.parent / "mock-data"


class BaseRepository:
    def __init__(self, filename: str):
        self._path = MOCK_DATA_DIR / filename

    def _load(self) -> list | dict:
        return json.loads(self._path.read_text())


class VehicleRepository(BaseRepository):
    def __init__(self):
        super().__init__("vehicles.json")

    def get_by_registration(self, reg: str) -> dict | None:
        for v in self._load():
            if v["registration_number"] == reg:
                return v
        return None

    def get_all(self) -> list[dict]:
        return self._load()


class VehicleClaimRepository(BaseRepository):
    def __init__(self):
        super().__init__("vehicle_claims.json")

    def get_by_vehicle(self, reg: str) -> list[dict]:
        return [c for c in self._load() if c["registration_number"] == reg]

    def count_by_vehicle(self, reg: str) -> int:
        return len(self.get_by_vehicle(reg))


class VehicleAccidentRepository(BaseRepository):
    def __init__(self):
        super().__init__("vehicle_accidents.json")

    def get_by_vehicle(self, reg: str) -> list[dict]:
        return [a for a in self._load() if a["registration_number"] == reg]

    def count_by_vehicle(self, reg: str) -> int:
        return len(self.get_by_vehicle(reg))


class VehicleWriteoffRepository(BaseRepository):
    def __init__(self):
        super().__init__("vehicle_writeoffs.json")

    def get_by_vehicle(self, reg: str) -> dict | None:
        for w in self._load():
            if w["registration_number"] == reg:
                return w
        return None


class VehicleBlacklistRepository(BaseRepository):
    def __init__(self):
        super().__init__("vehicle_blacklist.json")

    def is_blacklisted(self, vin: str = "", reg: str = "") -> dict | None:
        for entry in self._load():
            if vin and entry.get("vin") == vin:
                return entry
            if reg and entry.get("registration_number") == reg:
                return entry
        return None


class VehicleFinancingRepository(BaseRepository):
    def __init__(self):
        super().__init__("vehicle_financing.json")

    def get_by_vehicle(self, reg: str) -> dict | None:
        for f in self._load():
            if f["registration_number"] == reg:
                return f
        return None


class VehicleOwnershipRepository(BaseRepository):
    def __init__(self):
        super().__init__("vehicle_ownership_history.json")

    def get_by_vehicle(self, reg: str) -> list[dict]:
        for entry in self._load():
            if entry["registration_number"] == reg:
                return entry.get("transfers", [])
        return []

    def count_owners(self, reg: str) -> int:
        return len(self.get_by_vehicle(reg))

    def has_frequent_transfers(self, reg: str) -> bool:
        transfers = self.get_by_vehicle(reg)
        if len(transfers) < 3:
            return False
        dates = []
        for t in transfers:
            try:
                dates.append(datetime.strptime(t["transfer_date"], "%Y-%m-%d"))
            except (ValueError, KeyError):
                continue
        if len(dates) < 3:
            return False
        dates.sort()
        gaps = [(dates[i + 1] - dates[i]).days for i in range(len(dates) - 1)]
        avg_gap = sum(gaps) / len(gaps)
        return avg_gap < 730  # less than 2 years avg between transfers


class VehicleUsageRepository(BaseRepository):
    def __init__(self):
        super().__init__("vehicle_usage.json")

    def get_by_vehicle(self, reg: str) -> dict | None:
        for u in self._load():
            if u["registration_number"] == reg:
                return u
        return None


class VehicleTheftRepository(BaseRepository):
    def __init__(self):
        super().__init__("vehicle_theft_registry.json")

    def get_by_vehicle(self, reg: str) -> dict | None:
        for t in self._load():
            if t["registration_number"] == reg:
                return t
        return None


class VehicleMarketValueRepository(BaseRepository):
    def __init__(self):
        super().__init__("vehicle_market_values.json")

    def get_by_make_model(self, make: str, model: str, year: int) -> dict | None:
        for m in self._load():
            if m["make"].lower() == make.lower() and m["model"].lower() == model.lower() and m["year"] == year:
                return m
        return None


class HighRiskModelRepository(BaseRepository):
    def __init__(self):
        super().__init__("high_risk_models.json")

    def is_high_risk(self, make: str, model: str) -> dict | None:
        for h in self._load():
            if h["make"].lower() == make.lower() and h["model"].lower() == model.lower():
                return h
        return None


class PolicyVehicleRepository(BaseRepository):
    def __init__(self):
        super().__init__("policy_vehicle_mapping.json")

    def vehicle_on_policy(self, policy_number: str, reg: str) -> bool:
        for p in self._load():
            if p["policy_number"] == policy_number and p["registration_number"] == reg:
                return True
        return False
