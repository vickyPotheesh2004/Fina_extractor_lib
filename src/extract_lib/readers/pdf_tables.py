from __future__ import annotations


def read_pdf_tables(pdf_path: str):
    try:
        import pdfplumber  # type: ignore
    except Exception:
        return {"source": "pdf_table", "path": pdf_path, "cells": [], "error": "pdfplumber_unavailable"}

    cells = []
    prev_headers = None
    with pdfplumber.open(pdf_path) as pdf:
        for page_no, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables() or []
            for table_no, table in enumerate(tables, start=1):
                if not table:
                    continue
                raw_headers = [str(c or "").strip() for c in table[0]]
                headers = raw_headers
                data_rows = table[1:]

                # Cross-page continuation: if header row is mostly empty, reuse prior header.
                non_empty = sum(1 for h in raw_headers if h)
                if non_empty <= 1 and prev_headers is not None:
                    headers = prev_headers
                    data_rows = table
                else:
                    prev_headers = headers

                for row in data_rows:
                    row_header = str((row[0] if row else "") or "").strip()
                    for ci, raw_val in enumerate(row[1:], start=1):
                        cells.append(
                            {
                                "row_header": row_header,
                                "col_header": headers[ci] if ci < len(headers) else "",
                                "value": str(raw_val or "").strip(),
                                "page": page_no,
                                "table_number": table_no,
                            }
                        )
    return {"source": "pdf_table", "path": pdf_path, "cells": cells}
