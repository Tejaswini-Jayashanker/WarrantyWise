from __future__ import annotations

from pathlib import Path

TEXT_EXTENSIONS = {".txt", ".md", ".csv", ".log"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"}
PDF_EXTENSIONS = {".pdf"}


class ExtractionError(RuntimeError):
    pass


def extract_text(path: str | Path) -> str:
    source = Path(path)
    if not source.exists():
        raise ExtractionError(f"File not found: {source}")
    suffix = source.suffix.lower()
    if suffix in TEXT_EXTENSIONS:
        return source.read_text(encoding="utf-8", errors="ignore")
    if suffix in IMAGE_EXTENSIONS:
        return _extract_image_text(source)
    if suffix in PDF_EXTENSIONS:
        return _extract_pdf_text(source)
    raise ExtractionError(f"Unsupported file type: {suffix}. Use txt, image, or PDF files.")


def _extract_image_text(path: Path) -> str:
    try:
        from PIL import Image
        import pytesseract
    except Exception as exc:  # noqa: BLE001 - optional dependency message.
        raise ExtractionError(
            "Image OCR needs optional packages and system Tesseract. "
            "Install with: pip install 'warrantywise[ocr]' and install tesseract-ocr."
        ) from exc
    return pytesseract.image_to_string(Image.open(path))


def _extract_pdf_text(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except Exception as exc:  # noqa: BLE001 - optional dependency message.
        raise ExtractionError("PDF text extraction needs: pip install 'warrantywise[pdf]'.") from exc
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    text = "\n".join(pages).strip()
    if not text:
        raise ExtractionError("No embedded PDF text found. Convert page to image and use OCR.")
    return text
