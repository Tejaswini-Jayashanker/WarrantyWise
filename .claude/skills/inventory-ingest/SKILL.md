---
name: inventory-ingest
description: "Use when: saving appliance receipts, warranty cards, serial numbers, product photos, PDFs, or text files into the local WarrantyWise inventory."
---

# Inventory Ingest

Use this skill to add a product, receipt, warranty card, or serial number to WarrantyWise.

## Inputs

- file path to receipt, warranty card, product photo, PDF, or text file
- optional product name
- optional category
- optional brand
- optional vendor
- optional serial number
- optional purchase date
- optional warranty length

## Procedure

1. Prefer the local command `python -m warrantywise.cli ingest <path>`.
2. If OCR is missing for an image, tell the user to install `warrantywise[ocr]` and system `tesseract-ocr`.
3. If extraction is incomplete, use manual flags such as `--product`, `--serial`, or `--warranty-months`.
4. Save the item locally in SQLite.
5. Keep private receipts in `data/attachments/`, which is ignored by git.

## Example

```bash
python -m warrantywise.cli ingest receipt.jpg \
  --category appliance \
  --product "Washing Machine" \
  --warranty-months 24
```

## Output

Return the saved item ID, extracted fields, and any missing fields the user should fill manually.
