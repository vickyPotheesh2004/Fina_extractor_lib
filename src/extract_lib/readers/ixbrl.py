from __future__ import annotations


def _normalize_context_period(text: str) -> str:
    t = (text or "").upper()
    if "Q1" in t:
        return "Q1"
    if "Q2" in t:
        return "Q2"
    if "Q3" in t:
        return "Q3"
    if "Q4" in t:
        return "Q4"
    for year in range(1990, 2101):
        ys = str(year)
        if ys in t:
            return ys
    return ""


def read_ixbrl(ixbrl_path: str):
    try:
        from lxml import etree  # type: ignore
    except Exception:
        return {"source": "ixbrl", "path": ixbrl_path, "facts": [], "error": "lxml_unavailable"}

    parser = etree.HTMLParser(recover=True)
    tree = etree.parse(ixbrl_path, parser)
    facts = []
    contexts = {}

    for ctx in tree.xpath("//*[local-name()='context']"):
        cid = ctx.get("id", "")
        text = " ".join(t.strip() for t in ctx.itertext() if t and t.strip())
        contexts[cid] = text

    for elem in tree.xpath("//*[contains(name(), 'nonFraction') or contains(name(), 'nonNumeric')]"):
        name = elem.get("name") or elem.get("format") or ""
        context_ref = elem.get("contextRef", "")
        facts.append(
            {
                "name": name,
                "contextRef": context_ref,
                "contextText": contexts.get(context_ref, ""),
                "contextPeriod": _normalize_context_period(contexts.get(context_ref, "")),
                "unitRef": elem.get("unitRef", ""),
                "value": "".join(elem.itertext()).strip(),
            }
        )

    return {"source": "ixbrl", "path": ixbrl_path, "facts": facts, "contexts": contexts}
