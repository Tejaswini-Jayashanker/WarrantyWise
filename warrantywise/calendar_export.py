from __future__ import annotations

from datetime import datetime
from pathlib import Path

from .schema import BillReminder, InventoryItem


def ics_date(value: str) -> str:
    return value.replace("-", "")


def escape_text(value: str) -> str:
    return value.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")


def event(uid: str, date_value: str, summary: str, description: str) -> str:
    stamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    day = ics_date(date_value)
    return "\n".join(
        [
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{day}",
            f"SUMMARY:{escape_text(summary)}",
            f"DESCRIPTION:{escape_text(description)}",
            "BEGIN:VALARM",
            "TRIGGER:-P14D",
            "ACTION:DISPLAY",
            f"DESCRIPTION:{escape_text(summary)}",
            "END:VALARM",
            "END:VEVENT",
        ]
    )


def write_calendar(items: list[InventoryItem], bills: list[BillReminder], output: str | Path) -> Path:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//WarrantyWise//Home Inventory//EN"]
    for item in items:
        if item.warranty_end_date:
            lines.append(
                event(
                    f"warranty-{item.id}@warrantywise.local",
                    item.warranty_end_date,
                    f"Warranty ends: {item.product_name}",
                    f"Serial: {item.serial_number or 'unknown'}; File: {item.file_path or 'none'}",
                )
            )
    for bill in bills:
        lines.append(
            event(
                f"bill-{bill.id}@warrantywise.local",
                bill.due_date,
                f"Bill due: {bill.name}",
                f"Payee: {bill.payee or 'unknown'}; Amount: {bill.amount if bill.amount is not None else 'unknown'}",
            )
        )
    lines.append("END:VCALENDAR")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
