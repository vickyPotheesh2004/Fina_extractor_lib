from __future__ import annotations


def read_xlsx(xlsx_path: str):
    try:
        from openpyxl import load_workbook  # type: ignore
    except Exception:
        return {"source": "xlsx", "path": xlsx_path, "sheets": {}, "error": "openpyxl_unavailable"}

    wb = load_workbook(xlsx_path, data_only=True, read_only=True)
    sheets = {}
    for ws in wb.worksheets:
        rows = []
        for row in ws.iter_rows(values_only=True):
            rows.append([("" if c is None else str(c).strip()) for c in row])
        sheets[ws.title] = rows
    return {"source": "xlsx", "path": xlsx_path, "sheets": sheets}
