# Safety And Privacy

WarrantyWise is local-first.

## Local Data

Private files are saved locally in:

```text
data/
```

The `data/` folder is ignored by git.

## No Automatic Payments

WarrantyWise can remind you to pay a bill. It cannot pay the bill.

The app denies workflows that try to store or submit:

- card numbers
- UPI PINs
- bank passwords
- OTPs
- wallet credentials

## Calendar

The current calendar feature exports an `.ics` file. You import it yourself.

This avoids storing Google Calendar or Apple account tokens in the app.

## Future Integrations

If Google Calendar API or phone upload support is added later, secrets should go in `.env` and never into git.
