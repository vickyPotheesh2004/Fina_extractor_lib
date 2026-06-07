def norm_period(col_header: str):
    text = str(col_header or "").upper().strip()
    if not text:
        return ""
    if "TTM" in text or "TRAILING TWELVE MONTHS" in text:
        return "TTM"
    for q in ("Q1", "Q2", "Q3", "Q4"):
        if q in text:
            return q
    if "FY" in text:
        return text
    if any(str(y) in text for y in range(1990, 2101)):
        return text
    return ""
