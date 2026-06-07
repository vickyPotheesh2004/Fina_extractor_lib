def norm_sign(s):
    if s is None:
        return None
    s = str(s).strip()
    if s.startswith("(") and s.endswith(")"):
        return "-" + s[1:-1].strip()
    return s
