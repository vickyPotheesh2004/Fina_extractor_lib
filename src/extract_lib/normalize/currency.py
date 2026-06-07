def norm_currency(s: str):
    t = str(s or "").strip()
    if "$" in t or "usd" in t.lower():
        return t.replace("$", "").strip(), "USD"
    if "€" in t or "eur" in t.lower():
        return t.replace("€", "").strip(), "EUR"
    return t, ""
