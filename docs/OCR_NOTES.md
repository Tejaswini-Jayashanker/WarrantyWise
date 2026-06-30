# OCR Notes

WarrantyWise works without OCR if you use text files.

For photos, install OCR support:

```bash
pip install "warrantywise[ocr]"
sudo apt-get install tesseract-ocr
```

Then ingest a photo:

```bash
python -m warrantywise.cli ingest receipt.jpg
```

OCR quality depends on the photo.

Tips:

- Use good lighting.
- Keep the receipt flat.
- Avoid blur.
- Make serial numbers readable.
- Crop unnecessary background if needed.

If OCR fails, you can still add fields manually:

```bash
python -m warrantywise.cli add \
  --product "Microwave" \
  --serial MW-12345 \
  --purchase-date 2026-06-01 \
  --warranty-months 12
```
