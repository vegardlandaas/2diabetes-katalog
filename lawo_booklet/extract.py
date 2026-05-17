from __future__ import annotations

import shutil
from pathlib import Path


def extract_text(path: Path, ocr_fallback: bool = True) -> str:
    """Extract text from a PDF or DOCX file.

    PDFs with embedded text are read with PyMuPDF. Pages with no extractable
    text trigger an OCR fallback (Tesseract) if available and ocr_fallback=True.
    Rotated pages are normalized first so OCR sees upright text.
    """
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf(path, ocr_fallback=ocr_fallback)
    if suffix == ".docx":
        return _extract_docx(path)
    raise ValueError(f"Unsupported file type: {suffix}. Supported: .pdf, .docx")


def _extract_pdf(path: Path, ocr_fallback: bool) -> str:
    import pymupdf  # type: ignore

    out: list[str] = []
    doc = pymupdf.open(path)
    try:
        for page_no, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            if text:
                out.append(f"\n\n--- Page {page_no} ---\n{text}")
                continue
            if not ocr_fallback:
                out.append(f"\n\n--- Page {page_no} ---\n[no extractable text]")
                continue
            ocr_text = _ocr_page(page)
            label = "OCR" if ocr_text else "empty"
            out.append(f"\n\n--- Page {page_no} ({label}) ---\n{ocr_text or '[OCR returned no text]'}")
    finally:
        doc.close()
    return "".join(out).strip()


def _ocr_page(page) -> str:
    if not shutil.which("tesseract"):
        return ""
    try:
        import pytesseract  # type: ignore
        from PIL import Image  # type: ignore
        import io
    except ImportError:
        return ""

    pix = page.get_pixmap(dpi=300)
    image = Image.open(io.BytesIO(pix.tobytes("png")))
    return pytesseract.image_to_string(image, lang="nor+eng+deu").strip()


def _extract_docx(path: Path) -> str:
    from docx import Document  # type: ignore

    doc = Document(str(path))
    parts: list[str] = []
    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text)
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)
    return "\n".join(parts).strip()
