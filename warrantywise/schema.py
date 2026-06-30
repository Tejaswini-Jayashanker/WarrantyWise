from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from typing import Any


def today_iso() -> str:
    return date.today().isoformat()


@dataclass(frozen=True)
class InventoryItem:
    id: int | None
    product_name: str
    category: str = "general"
    brand: str = ""
    vendor: str = ""
    serial_number: str = ""
    purchase_date: str = ""
    warranty_end_date: str = ""
    amount: float | None = None
    file_path: str = ""
    notes: str = ""
    created_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class BillReminder:
    id: int | None
    name: str
    payee: str
    amount: float | None
    due_date: str
    status: str = "draft"
    notes: str = ""
    created_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
