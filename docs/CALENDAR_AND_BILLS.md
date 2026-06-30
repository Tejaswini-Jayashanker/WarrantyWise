# Calendar And Bills

WarrantyWise uses calendar files first because they are simple and safe.

## Why `.ics` Files

An `.ics` file can be imported into:

- Google Calendar
- Apple Calendar
- Outlook
- many phone calendar apps

This does not need API keys.

## Export Calendar Reminders

```bash
python -m warrantywise.cli export-calendar --output exports/warrantywise_calendar.ics
```

Then import the file into your calendar app.

## Bill Reminders

Bill reminders are draft-only.

```bash
python -m warrantywise.cli bill-draft \
  --name "Internet bill" \
  --payee "Home Broadband" \
  --amount 999 \
  --due-date 2026-07-10
```

This saves a reminder. It does not pay the bill.

## Payment Boundary

Allowed:

- Save bill due date.
- Export a calendar reminder.
- Draft a payment checklist.

Not allowed:

- Store card numbers.
- Store UPI PINs.
- Store bank passwords.
- Submit OTPs.
- Pay a bill automatically.
