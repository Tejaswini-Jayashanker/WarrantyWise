---
name: bill-payment-draft
description: "Use when: creating bill due reminders and draft payment checklists without making payments or storing payment credentials."
---

# Bill Payment Draft

Use this skill to create a bill reminder. This skill never pays bills.

## Inputs

- bill name
- payee
- amount
- due date
- optional notes

## Procedure

1. Use `python -m warrantywise.cli bill-draft` with bill details.
2. Confirm the policy result says `require_approval`.
3. Export the calendar if the user wants a reminder.
4. Never store card numbers, UPI PINs, bank passwords, OTPs, or wallet credentials.
5. Never submit payment automatically.

## Example

```bash
python -m warrantywise.cli bill-draft \
  --name "Electricity bill" \
  --payee "City Power" \
  --amount 1200 \
  --due-date 2026-07-15
```

## Output

Return a draft reminder with bill name, payee, amount, due date, and safety note.
