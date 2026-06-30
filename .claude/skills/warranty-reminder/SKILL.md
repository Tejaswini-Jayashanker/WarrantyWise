---
name: warranty-reminder
description: "Use when: finding warranties that end soon, exporting calendar reminders, or helping users locate bills and warranty files before coverage ends."
---

# Warranty Reminder

Use this skill to find warranties ending soon and create calendar reminders.

## Inputs

- look-ahead days, default 60 or 90
- optional product query
- optional output `.ics` path

## Procedure

1. Use `python -m warrantywise.cli due --days <N>` to find warranties ending soon.
2. Use `python -m warrantywise.cli search <query>` when the user asks where a bill or receipt is.
3. Use `python -m warrantywise.cli export-calendar --output exports/warrantywise_calendar.ics` to create calendar events.
4. Tell the user to import the `.ics` file into Google Calendar, Apple Calendar, or Outlook.
5. Do not ask for calendar account passwords.

## Example

```bash
python -m warrantywise.cli due --days 90
python -m warrantywise.cli export-calendar --output exports/warrantywise_calendar.ics
```

## Output

Return products, serial numbers, warranty end dates, file paths, and the calendar file path.
