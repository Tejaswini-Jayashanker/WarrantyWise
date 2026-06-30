from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

from .schema import BillReminder, InventoryItem, today_iso

DEFAULT_DB = Path("data/warrantywise.sqlite3")


def connect(db_path: str | Path = DEFAULT_DB) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str | Path = DEFAULT_DB) -> None:
    with connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS inventory_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'general',
                brand TEXT NOT NULL DEFAULT '',
                vendor TEXT NOT NULL DEFAULT '',
                serial_number TEXT NOT NULL DEFAULT '',
                purchase_date TEXT NOT NULL DEFAULT '',
                warranty_end_date TEXT NOT NULL DEFAULT '',
                amount REAL,
                file_path TEXT NOT NULL DEFAULT '',
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS bill_reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                payee TEXT NOT NULL DEFAULT '',
                amount REAL,
                due_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'draft',
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            """
        )


def add_item(item: InventoryItem, db_path: str | Path = DEFAULT_DB) -> int:
    init_db(db_path)
    with connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO inventory_items (
                product_name, category, brand, vendor, serial_number,
                purchase_date, warranty_end_date, amount, file_path, notes, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item.product_name,
                item.category,
                item.brand,
                item.vendor,
                item.serial_number,
                item.purchase_date,
                item.warranty_end_date,
                item.amount,
                item.file_path,
                item.notes,
                item.created_at or today_iso(),
            ),
        )
        return int(cursor.lastrowid)


def add_bill(reminder: BillReminder, db_path: str | Path = DEFAULT_DB) -> int:
    init_db(db_path)
    with connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO bill_reminders (name, payee, amount, due_date, status, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                reminder.name,
                reminder.payee,
                reminder.amount,
                reminder.due_date,
                reminder.status,
                reminder.notes,
                reminder.created_at or today_iso(),
            ),
        )
        return int(cursor.lastrowid)


def row_to_item(row: sqlite3.Row) -> InventoryItem:
    return InventoryItem(**dict(row))


def row_to_bill(row: sqlite3.Row) -> BillReminder:
    return BillReminder(**dict(row))


def list_items(db_path: str | Path = DEFAULT_DB) -> list[InventoryItem]:
    init_db(db_path)
    with connect(db_path) as conn:
        rows = conn.execute("SELECT * FROM inventory_items ORDER BY warranty_end_date, product_name").fetchall()
    return [row_to_item(row) for row in rows]


def search_items(query: str, db_path: str | Path = DEFAULT_DB) -> list[InventoryItem]:
    init_db(db_path)
    token = f"%{query.lower()}%"
    with connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT * FROM inventory_items
            WHERE lower(product_name) LIKE ?
               OR lower(category) LIKE ?
               OR lower(brand) LIKE ?
               OR lower(vendor) LIKE ?
               OR lower(serial_number) LIKE ?
               OR lower(notes) LIKE ?
            ORDER BY warranty_end_date, product_name
            """,
            (token, token, token, token, token, token),
        ).fetchall()
    return [row_to_item(row) for row in rows]


def due_items(cutoff_date: str, db_path: str | Path = DEFAULT_DB) -> list[InventoryItem]:
    init_db(db_path)
    with connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT * FROM inventory_items
            WHERE warranty_end_date != '' AND warranty_end_date <= ?
            ORDER BY warranty_end_date, product_name
            """,
            (cutoff_date,),
        ).fetchall()
    return [row_to_item(row) for row in rows]


def list_bills(db_path: str | Path = DEFAULT_DB) -> list[BillReminder]:
    init_db(db_path)
    with connect(db_path) as conn:
        rows = conn.execute("SELECT * FROM bill_reminders ORDER BY due_date, name").fetchall()
    return [row_to_bill(row) for row in rows]


def as_table(items: Iterable[InventoryItem]) -> str:
    rows = list(items)
    if not rows:
        return "No items found."
    lines = ["ID | Product | Serial | Purchase | Warranty End | File"]
    lines.append("---|---------|--------|----------|--------------|-----")
    for item in rows:
        lines.append(
            f"{item.id} | {item.product_name} | {item.serial_number or '-'} | "
            f"{item.purchase_date or '-'} | {item.warranty_end_date or '-'} | {item.file_path or '-'}"
        )
    return "\n".join(lines)
