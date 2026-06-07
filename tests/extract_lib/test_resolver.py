from extract_lib.resolver import resolve_metric


CELLS = [
    {"row_header": "Representative revenue-generating activities", "col_header": "", "value": "• 53.8"},
    {"row_header": "Net sales", "col_header": "2022", "value": "34,229"},
    {"row_header": "Cost of sales", "col_header": "2022", "value": "19,232"},
]


def test_resolver_picks_correct_revenue():
    r = resolve_metric("revenue", CELLS, period="2022")
    assert r.value == 34229.0
    assert r.valid


def test_resolver_rejects_decoy():
    r = resolve_metric("revenue", [CELLS[0]])
    assert r.value is None
    assert not r.valid
