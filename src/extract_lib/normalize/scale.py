def norm_scale(value, units_note: str = ""):
    note = (units_note or "").lower().strip()
    mult = 1.0
    if "billion" in note or note.endswith("bn") or " in b " in f" {note} ":
        mult = 1e9
    elif "million" in note or note.endswith("mm") or " in m " in f" {note} ":
        mult = 1e6
    elif "thousand" in note or "000s" in note:
        mult = 1e3
    try:
        return float(value) * mult, mult
    except (TypeError, ValueError):
        return value, mult
