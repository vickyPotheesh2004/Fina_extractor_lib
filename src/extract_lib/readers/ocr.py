def read_ocr(pdf_path: str):
    # Deterministic placeholder: explicit non-guessing fallback.
    return {"source": "ocr", "path": pdf_path, "pages": [], "status": "not_configured"}
