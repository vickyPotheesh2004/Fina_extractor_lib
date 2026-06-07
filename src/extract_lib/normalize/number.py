import re


_NOISE_PATTERNS = [
    r"\bnote\s*\d+\b",
    r"\bsee\s+note\b",
    r"\bunaudited\b",
]


def _strip_noise(text: str) -> str:
    out = text
    for pat in _NOISE_PATTERNS:
        out = re.sub(pat, "", out, flags=re.IGNORECASE)
    return out.strip()


def norm_number(s):
    """Parse a financial number safely, return None on ambiguous/junk values."""
    if s is None:
        return None

    text = _strip_noise(str(s).strip())
    if not text:
        return None

    # Reject likely sentence-like content.
    if len(text) > 40 and re.search(r"[A-Za-z]{3,}", text):
        return None

    neg = text.startswith("(") and text.endswith(")")
    text = text.strip("()").strip()

    # Common artifacts.
    text = text.replace("$", "").replace("€", "").replace("£", "")
    text = text.replace("%", "").replace("\u00a0", " ").replace(" ", "")

    # Keep only the first numeric token if separated by delimiters.
    token_match = re.search(r"[-+]?\d[\d,]*(?:\.\d+)?", text)
    if not token_match:
        return None
    token = token_match.group(0)

    # Handle 1.234,56 style commas if needed.
    if token.count(",") == 1 and token.count(".") >= 1 and token.rfind(",") > token.rfind("."):
        token = token.replace(".", "").replace(",", ".")
    else:
        token = token.replace(",", "")

    if not re.fullmatch(r"[-+]?\d+(?:\.\d+)?", token):
        return None

    val = float(token)
    if neg and val > 0:
        val = -val
    return val
