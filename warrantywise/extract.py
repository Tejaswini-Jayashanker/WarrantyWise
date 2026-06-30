from __future__ import annotations

import re
from calendar import monthrange
from datetime import date

DATE_PATTERNS = [
    r"\b(20\d{2}[-/][01]?\d[-/][0-3]?\d)\b",
    r"\b([0-3]?\d[-/][01]?\d[-/]20\d{2})\b",
]

SERIAL_PATTERNS = [
    r"(?:serial\s*(?:number|no\.?)?|s/n|sn)\s*[:#-]?\s*([A-Z0-9-]{5,})",
    r"(?:imei)\s*[:#-]?\s*([A-Z0-9-]{10,})",
]

AMOUNT_PATTERN = r"(?:total|amount|paid|price)\s*[:#-]?\s*(?:rs\.?|inr|usd|\$)?\s*([0-9]+(?:\.[0-9]{1,2})?)"
WARRANTY_MONTH_PATTERN = r"(?:warranty|coverage)\s*[:#-]?\s*([0-9]{1,2})\s*(?:months|month|mo)"
WARRANTY_YEAR_PATTERN = r"(?:warranty|coverage)\s*[:#-]?\s*([0-9]{1,2})\s*(?:years|year|yr)"

COMMON_PRODUCTS = [
    "washing machine",
    "refrigerator",
    "fridge",
    "air conditioner",
    "microwave",
    "laptop",
    "television",
    "tv",
    "water purifier",
    "dishwasher",
    "phone",
    "vacuum cleaner",
]


def parse_date(value: str) -> str:
    cleaned = value.strip().replace("/", "-")
    parts = cleaned.split("-")
    if len(parts[0]) == 4:
        year, month, day = [int(part) for part in parts]
    else:
        day, month, year = [int(part) for part in parts]
    return date(year, month, day).isoformat()


def first_date(text: str) -> str:
    for pattern in DATE_PATTERNS:
        match = re.search(pattern, text)
        if match:
            try:
                return parse_date(match.group(1))
            except ValueError:
                continue
    return ""


def all_dates(text: str) -> list[str]:
    dates: list[str] = []
    for pattern in DATE_PATTERNS:
        for match in re.finditer(pattern, text):
            try:
                parsed = parse_date(match.group(1))
            except ValueError:
                continue
            if parsed not in dates:
                dates.append(parsed)
    return sorted(dates)


def infer_product_name(text: str) -> str:
    lowered = text.lower()
    for product in COMMON_PRODUCTS:
        if product in lowered:
            return product.title()
    for line in text.splitlines():
        cleaned = line.strip(" -:\t")
        if len(cleaned) >= 4 and not re.search(r"invoice|receipt|total|date|serial", cleaned, re.I):
            return cleaned[:80]
    return "Unknown Product"


def infer_serial(text: str) -> str:
    for pattern in SERIAL_PATTERNS:
        match = re.search(pattern, text, re.I)
        if match:
            return match.group(1).strip().upper()
    return ""


def infer_amount(text: str) -> float | None:
    match = re.search(AMOUNT_PATTERN, text, re.I)
    if not match:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


def infer_warranty_months(text: str) -> int | None:
    match = re.search(WARRANTY_MONTH_PATTERN, text, re.I)
    if match:
        return int(match.group(1))
    match = re.search(WARRANTY_YEAR_PATTERN, text, re.I)
    if match:
        return int(match.group(1)) * 12
    return None


def add_months(start_date: str, months: int) -> str:
    year, month, day = [int(part) for part in start_date.split("-")]
    month_index = month - 1 + months
    target_year = year + month_index // 12
    target_month = month_index % 12 + 1
    target_day = min(day, monthrange(target_year, target_month)[1])
    return date(target_year, target_month, target_day).isoformat()


def extract_fields(text: str, *, default_warranty_months: int = 12) -> dict[str, object]:
    dates = all_dates(text)
    purchase_date = dates[0] if dates else ""
    warranty_months = infer_warranty_months(text) or default_warranty_months
    warranty_end = add_months(purchase_date, warranty_months) if purchase_date else ""
    return {
        "product_name": infer_product_name(text),
        "serial_number": infer_serial(text),
        "purchase_date": purchase_date,
        "warranty_months": warranty_months,
        "warranty_end_date": warranty_end,
        "amount": infer_amount(text),
    }
