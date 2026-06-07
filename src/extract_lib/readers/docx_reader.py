from __future__ import annotations


def read_docx(docx_path: str):
    try:
        from docx import Document  # type: ignore
    except Exception:
        return {"source": "docx", "path": docx_path, "paragraphs": [], "tables": [], "error": "python_docx_unavailable"}

    doc = Document(docx_path)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text and p.text.strip()]
    tables = []
    for ti, table in enumerate(doc.tables, start=1):
        rows = []
        for row in table.rows:
            rows.append([cell.text.strip() for cell in row.cells])
        tables.append({"table_number": ti, "rows": rows})
    return {"source": "docx", "path": docx_path, "paragraphs": paragraphs, "tables": tables}
