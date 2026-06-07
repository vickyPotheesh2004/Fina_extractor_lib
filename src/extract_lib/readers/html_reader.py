from __future__ import annotations


def read_html(html: str):
    try:
        from bs4 import BeautifulSoup  # type: ignore
    except Exception:
        return {"source": "html", "tables": [], "error": "bs4_unavailable"}

    soup = BeautifulSoup(html, "html.parser")
    tables = []
    for ti, table in enumerate(soup.find_all("table"), start=1):
        rows = []
        for tr in table.find_all("tr"):
            cells = tr.find_all(["th", "td"])
            rows.append([c.get_text(" ", strip=True) for c in cells])
        tables.append({"table_number": ti, "rows": rows})
    return {"source": "html", "tables": tables}
