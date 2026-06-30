# How WarrantyWise Works

WarrantyWise has four simple parts.

## 1. Read The File

The file can be:

- a text receipt
- a warranty card text file
- a PDF with selectable text
- a photo, if OCR is installed

The command is:

```bash
python -m warrantywise.cli ingest path/to/file
```

## 2. Extract Useful Details

WarrantyWise looks for:

- product name
- serial number
- purchase date
- warranty period
- warranty end date
- price or amount

You can override anything manually with command flags.

## 3. Save Locally

The item is saved in SQLite:

```text
data/warrantywise.sqlite3
```

The receipt or warranty file is copied to:

```text
data/attachments/
```

Both folders are ignored by git.

## 4. Remind You Later

WarrantyWise can export an `.ics` calendar file. Import this file into your calendar app.

The exported events include a display reminder 14 days before the date.
