from __future__ import annotations


def read_pdf_text(pdf_path: str):
    try:
        import pdfplumber  # type: ignore
    except Exception:
        return {"source": "pdf_text", "path": pdf_path, "pages": [], "error": "pdfplumber_unavailable"}

    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for idx, page in enumerate(pdf.pages, start=1):
            pages.append({"page": idx, "text": page.extract_text() or ""})
    return {"source": "pdf_text", "path": pdf_path, "pages": pages}
