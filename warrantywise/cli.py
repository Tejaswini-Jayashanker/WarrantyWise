from __future__ import annotations

import argparse
import json
import shutil
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from .calendar_export import write_calendar
from .db import DEFAULT_DB, add_bill, add_item, as_table, due_items, list_bills, list_items, search_items
from .extract import add_months, extract_fields
from .ocr import ExtractionError, extract_text
from .policy import evaluate_action
from .schema import BillReminder, InventoryItem, today_iso

ATTACHMENT_DIR = Path("data/attachments")


def print_json(payload: Any) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def copy_attachment(path: Path) -> str:
    ATTACHMENT_DIR.mkdir(parents=True, exist_ok=True)
    target = ATTACHMENT_DIR / path.name
    if path.resolve() != target.resolve():
        shutil.copy2(path, target)
    return str(target)


def item_from_args(args: argparse.Namespace, extracted: dict[str, object] | None = None) -> InventoryItem:
    extracted = extracted or {}
    purchase_date = args.purchase_date or str(extracted.get("purchase_date") or "")
    warranty_end = args.warranty_end or str(extracted.get("warranty_end_date") or "")
    if not warranty_end and purchase_date and args.warranty_months:
        warranty_end = add_months(purchase_date, args.warranty_months)
    amount = args.amount if args.amount is not None else extracted.get("amount")
    return InventoryItem(
        id=None,
        product_name=args.product or str(extracted.get("product_name") or "Unknown Product"),
        category=args.category,
        brand=args.brand,
        vendor=args.vendor,
        serial_number=args.serial or str(extracted.get("serial_number") or ""),
        purchase_date=purchase_date,
        warranty_end_date=warranty_end,
        amount=float(amount) if amount is not None else None,
        file_path=args.file_path or "",
        notes=args.notes,
        created_at=today_iso(),
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="warrantywise",
        description="Local home inventory, warranty tracker, bill reminders, and calendar export.",
    )
    parser.add_argument("--db", default=str(DEFAULT_DB), help="SQLite database path.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("init", help="Create the local SQLite database.")

    add = subparsers.add_parser("add", help="Add an item manually.")
    add_common_item_args(add)

    ingest = subparsers.add_parser("ingest", help="OCR or read a receipt/warranty file and add an item.")
    ingest.add_argument("path", type=Path, help="Receipt, warranty card, image, PDF, or text file.")
    ingest.add_argument("--no-copy", action="store_true", help="Store original path instead of copying into data/attachments.")
    ingest.add_argument("--default-warranty-months", type=int, default=12, help="Used when no warranty period is found.")
    add_common_item_args(ingest)

    subparsers.add_parser("list", help="List saved inventory items.")

    search = subparsers.add_parser("search", help="Search product, vendor, serial, notes, and category.")
    search.add_argument("query", help="Search text, such as washing machine or a serial number.")

    due = subparsers.add_parser("due", help="Show warranties ending soon.")
    due.add_argument("--days", type=int, default=60, help="Look ahead this many days.")

    bill = subparsers.add_parser("bill-draft", help="Create a draft bill reminder. This never pays bills.")
    bill.add_argument("--name", required=True, help="Bill name, such as Electricity bill.")
    bill.add_argument("--due-date", required=True, help="Due date in YYYY-MM-DD format.")
    bill.add_argument("--payee", default="", help="Payee or provider name.")
    bill.add_argument("--amount", type=float, default=None, help="Optional amount.")
    bill.add_argument("--notes", default="", help="Optional notes.")

    calendar = subparsers.add_parser("export-calendar", help="Write an .ics calendar file for warranty and bill reminders.")
    calendar.add_argument("--output", default="exports/warrantywise_calendar.ics", help="Output .ics file.")

    policy = subparsers.add_parser("policy-check", help="Check if an action is allowed.")
    policy.add_argument("action", help="Action name, such as draft_bill_payment or store_card_number.")
    return parser


def add_common_item_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--product", default="", help="Product name. Overrides extracted text.")
    parser.add_argument("--category", default="general", help="Category, such as appliance, laptop, phone.")
    parser.add_argument("--brand", default="", help="Brand name.")
    parser.add_argument("--vendor", default="", help="Store or seller.")
    parser.add_argument("--serial", default="", help="Serial number. Overrides extracted text.")
    parser.add_argument("--purchase-date", default="", help="YYYY-MM-DD purchase date.")
    parser.add_argument("--warranty-months", type=int, default=None, help="Warranty length in months.")
    parser.add_argument("--warranty-end", default="", help="YYYY-MM-DD warranty end date.")
    parser.add_argument("--amount", type=float, default=None, help="Purchase amount.")
    parser.add_argument("--notes", default="", help="Optional notes.")
    parser.set_defaults(file_path="")


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    db_path = args.db

    if args.command == "init":
        from .db import init_db

        init_db(db_path)
        print(f"Created database: {db_path}")
    elif args.command == "add":
        item_id = add_item(item_from_args(args), db_path)
        print_json({"id": item_id, "status": "saved"})
    elif args.command == "ingest":
        try:
            text = extract_text(args.path)
        except ExtractionError as exc:
            raise SystemExit(str(exc)) from exc
        extracted = extract_fields(text, default_warranty_months=args.default_warranty_months)
        args.file_path = str(args.path) if args.no_copy else copy_attachment(args.path)
        item = item_from_args(args, extracted)
        item_id = add_item(item, db_path)
        print_json({"id": item_id, "status": "saved", "extracted": extracted, "item": item.to_dict()})
    elif args.command == "list":
        print(as_table(list_items(db_path)))
    elif args.command == "search":
        print(as_table(search_items(args.query, db_path)))
    elif args.command == "due":
        cutoff = (date.today() + timedelta(days=args.days)).isoformat()
        print(as_table(due_items(cutoff, db_path)))
    elif args.command == "bill-draft":
        decision = evaluate_action("draft_bill_payment")
        reminder = BillReminder(
            id=None,
            name=args.name,
            payee=args.payee,
            amount=args.amount,
            due_date=args.due_date,
            status="draft",
            notes=args.notes,
            created_at=today_iso(),
        )
        bill_id = add_bill(reminder, db_path)
        print_json({"id": bill_id, "status": "draft_saved", "policy": decision.to_dict(), "bill": reminder.to_dict()})
    elif args.command == "export-calendar":
        output = write_calendar(list_items(db_path), list_bills(db_path), args.output)
        print_json({"status": "written", "output": str(output)})
    elif args.command == "policy-check":
        print_json(evaluate_action(args.action).to_dict())
    else:
        parser.error(f"Unknown command: {args.command}")


if __name__ == "__main__":
    main()
