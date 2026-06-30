# WarrantyWise

WarrantyWise is a simple local app that helps you keep track of home appliances, receipts, warranty cards, serial numbers, bill reminders, and calendar alerts.

The idea is simple: take a photo or save a receipt, let the app extract useful details, store everything in a local SQLite database, and create calendar reminders before the warranty expires.

It is local-first. Your receipts and warranty files stay on your computer unless you choose to sync or share them.

## What You Can Do

- Save appliances, gadgets, warranty cards, and receipts.
- Search later: `Where is my washing machine bill?`
- Extract product name, serial number, purchase date, warranty period, and price from text files, PDFs, or images.
- Export calendar reminders as an `.ics` file that can be imported into Google Calendar, Apple Calendar, Outlook, or other calendar apps.
- Add bill reminders as draft-only reminders.
- Use reusable skills and agents for inventory, warranty, calendar, and payment-safety workflows.

## Important Safety Note

WarrantyWise does not pay bills automatically. It does not store card numbers, UPI PINs, bank passwords, OTPs, or wallet credentials.

Payment-related features are draft-only. The app can remind you that a bill is due. You still pay it yourself in your bank, wallet, or official provider app.

## Quick Start

```bash
git clone https://github.com/Tejaswini-Jayashanker/WarrantyWise.git
cd WarrantyWise
python -m py_compile warrantywise/*.py
python scripts/smoke_test.py
```

Expected result:

```text
Smoke test passed
```

## Basic Commands

Create the local database:

```bash
python -m warrantywise.cli init
```

Add an item manually:

```bash
python -m warrantywise.cli add \
  --product "Washing Machine" \
  --category appliance \
  --brand AquaSpin \
  --serial WM-AX900-2026 \
  --purchase-date 2026-06-01 \
  --warranty-months 24 \
  --vendor "Bright Home Electronics" \
  --amount 32999
```

Read a receipt or warranty file and save it:

```bash
python -m warrantywise.cli ingest examples/sample_receipt.txt --category appliance
```

Search your inventory:

```bash
python -m warrantywise.cli search "washing machine"
python -m warrantywise.cli search WM-AX900
```

Show warranties ending soon:

```bash
python -m warrantywise.cli due --days 90
```

Create a draft bill reminder:

```bash
python -m warrantywise.cli bill-draft \
  --name "Electricity bill" \
  --payee "City Power" \
  --amount 1200 \
  --due-date 2026-07-15
```

Export reminders to a calendar file:

```bash
python -m warrantywise.cli export-calendar --output exports/warrantywise_calendar.ics
```

Then import `exports/warrantywise_calendar.ics` into Google Calendar, Apple Calendar, Outlook, or another calendar app.

## Where Files Are Saved

By default:

```text
data/warrantywise.sqlite3     Local SQLite database
data/attachments/             Copied receipts and warranty files
exports/                      Calendar files
```

These folders are ignored by git so your private receipts are not pushed.

## OCR Setup For Photos

Text files work without extra setup.

For images such as `.png`, `.jpg`, or `.jpeg`, install optional OCR tools:

```bash
pip install "warrantywise[ocr]"
sudo apt-get install tesseract-ocr
```

Then run:

```bash
python -m warrantywise.cli ingest path/to/receipt_photo.jpg --category appliance
```

If OCR is not installed, the app will tell you what is missing.

## PDF Setup

For PDFs with selectable text:

```bash
pip install "warrantywise[pdf]"
python -m warrantywise.cli ingest path/to/warranty.pdf
```

If a PDF is only scanned images, convert it to images and use OCR.

## Environment File

You do not need API keys for the current local app.

If future calendar or phone upload integrations are added, copy the example env file:

```bash
cp .env.example .env
```

Then fill only what you need:

```bash
GOOGLE_CALENDAR_CLIENT_ID=
GOOGLE_CALENDAR_CLIENT_SECRET=
GOOGLE_CALENDAR_ID=primary
WARRANTYWISE_PHONE_TOKEN=replace-with-a-long-random-token
```

Do not commit `.env`. It is ignored by git.

## Skills

Skills explain how to perform one reusable task.

Skills are stored in:

```text
.claude/skills/inventory-ingest/SKILL.md
.claude/skills/warranty-reminder/SKILL.md
.claude/skills/bill-payment-draft/SKILL.md
```

Example prompts:

```text
Use the inventory-ingest skill to save this washing machine receipt.
```

```text
Use the warranty-reminder skill to create calendar reminders for warranties ending in 90 days.
```

```text
Use the bill-payment-draft skill to create a reminder for my electricity bill without paying it.
```

## Agents

Agents are roles. They decide which skill or command to use.

Agents are stored in:

```text
.github/agents/home-inventory-orchestrator.agent.md
.github/agents/warranty-calendar-agent.agent.md
.github/agents/payment-safety-agent.agent.md
```

Example prompts in VS Code Copilot Chat:

```text
Use Home Inventory Orchestrator to ingest a receipt and save the item.
```

```text
Use Warranty Calendar Agent to export warranty reminders to an ICS file.
```

```text
Use Payment Safety Agent to check if a bill payment workflow is safe.
```

Simple rule:

- Use a skill when you know the task.
- Use an agent when you want the assistant to choose the safe workflow.

## Project Structure

```text
warrantywise/          Python package
examples/              Sample receipt for testing
scripts/               Smoke test
docs/                  Detailed explanations
.claude/skills/        Reusable task skills
.github/agents/        Reusable custom agents
```

## License

MIT License. See [LICENSE](LICENSE).
