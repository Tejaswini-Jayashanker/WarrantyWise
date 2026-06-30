from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable


def run_command(*args: str) -> str:
    completed = subprocess.run(
        [PYTHON, "-m", "warrantywise.cli", *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=True,
    )
    return completed.stdout.strip()


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db = str(Path(tmp) / "inventory.sqlite3")
        run_command("--db", db, "init")

        ingested = json.loads(
            run_command(
                "--db",
                db,
                "ingest",
                "examples/sample_receipt.txt",
                "--category",
                "appliance",
                "--vendor",
                "Bright Home Electronics",
            )
        )
        assert ingested["item"]["product_name"] == "Washing Machine"
        assert ingested["item"]["serial_number"] == "WM-AX900-2026"
        assert ingested["item"]["warranty_end_date"] == "2028-06-01"

        search = run_command("--db", db, "search", "washing")
        assert "Washing Machine" in search

        due = run_command("--db", db, "due", "--days", "800")
        assert "WM-AX900-2026" in due

        bill = json.loads(
            run_command(
                "--db",
                db,
                "bill-draft",
                "--name",
                "Electricity bill",
                "--payee",
                "City Power",
                "--amount",
                "1200",
                "--due-date",
                "2026-07-15",
            )
        )
        assert bill["policy"]["decision"] == "require_approval"

        ics_path = Path(tmp) / "calendar.ics"
        calendar = json.loads(run_command("--db", db, "export-calendar", "--output", str(ics_path)))
        assert calendar["status"] == "written"
        contents = ics_path.read_text(encoding="utf-8")
        assert "Warranty ends: Washing Machine" in contents
        assert "Bill due: Electricity bill" in contents

        blocked = json.loads(run_command("policy-check", "store_card_number"))
        assert blocked["decision"] == "deny"

    print("Smoke test passed")


if __name__ == "__main__":
    main()
