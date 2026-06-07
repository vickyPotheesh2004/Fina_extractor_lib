"""Extractor registry for FinBench extract_lib."""

DOMAINS = {}

DOMAINS["G01_readers"] = {
    "title": "Document Readers",
    "module": "readers",
    "extractors": [
        ("read_pdf_text", "PDF Text Reader", "reader", "Layout-aware text via pdfplumber", "pdf_path"),
        ("read_pdf_tables", "PDF Table Reader", "reader", "Recover tables via Camelot/pdfplumber", "pdf_path"),
        ("read_ocr", "OCR Reader", "reader", "pytesseract fallback for scanned PDFs", "pdf_path"),
        ("read_ixbrl", "iXBRL Tag Reader", "reader", "Parse us-gaap:* tagged facts (best SEC source)", "ixbrl_path"),
        ("read_docx", "DOCX Reader", "reader", "python-docx paragraphs + tables", "docx_path"),
        ("read_xlsx", "XLSX Reader", "reader", "openpyxl sheets + cells", "xlsx_path"),
        ("read_html", "HTML Table Reader", "reader", "bs4 table extraction", "html"),
    ],
}

DOMAINS["G02_structure"] = {
    "title": "Table Structure",
    "module": "structure",
    "extractors": [
        ("detect_header_row", "Header Row Detector", "structure", "Find which row holds column headers", "rows"),
        ("detect_units_note", "Units Note Detector", "structure", "Find 'in millions/thousands' caption", "page_text"),
        ("cluster_cells", "Cell Clusterer", "structure", "Group fragmented text into cells", "words"),
        ("link_row_col", "Row-Col Linker", "structure", "Attach row+col headers to each value", "grid"),
    ],
}

DOMAINS["G03_normalize"] = {
    "title": "Value Normalization",
    "module": "normalize",
    "extractors": [
        ("norm_number", "Number Parser", "normalize", "'34,229' -> 34229.0; reject non-numeric", "s"),
        ("norm_sign", "Sign Normalizer", "normalize", "'(1,234)' -> -1234 (accounting negatives)", "s"),
        ("norm_scale", "Scale Applier", "normalize", "Apply 'in millions' -> x1e6", "value, units_note"),
        ("norm_currency", "Currency Tagger", "normalize", "Strip $/EUR and tag currency", "s"),
        ("norm_percent", "Percent Parser", "normalize", "'12.5%' -> 0.125 or 12.5 per mode", "s"),
        ("norm_date", "Date Parser", "normalize", "Parse filing date strings", "s"),
        ("norm_period", "Period Resolver", "normalize", "Map column header -> FY/Q period", "col_header"),
    ],
}

DOMAINS["G04_resolve"] = {
    "title": "Metric Resolution",
    "module": "resolver",
    "extractors": [
        ("resolve_metric", "Metric Cell Resolver", "resolve", "Given metric+cells, return the ONE correct cell", "metric, cells, period"),
        ("score_cell", "Cell Scorer", "resolve", "Score how well a cell matches a metric", "metric, cell"),
        ("reject_decoy", "Decoy Rejecter", "resolve", "Drop cells matching anti-patterns", "metric, cell"),
    ],
}


def all_extractors():
    out = []
    for d in DOMAINS.values():
        out.extend(d["extractors"])
    return out


def count_summary():
    return {k: len(v["extractors"]) for k, v in DOMAINS.items()}
