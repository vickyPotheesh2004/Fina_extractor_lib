from extract_lib.evidence_graph import build_nodes, select_best
from extract_lib.guardrails import confidence_threshold


def test_evidence_graph_prefers_stronger_source():
    candidates = [
        {"row_header": "Net sales", "col_header": "2022", "value": "34,229", "source": "pdf_table"},
        {"row_header": "Revenue, net", "col_header": "2022", "value": "34229", "source": "ixbrl"},
    ]
    nodes = build_nodes("revenue", candidates, period="2022")
    best = select_best("revenue", nodes, min_score=confidence_threshold("revenue"))
    assert best is not None
    assert best.source == "ixbrl"
    assert best.value == 34229.0


def test_evidence_graph_abstains_on_decoy():
    candidates = [
        {"row_header": "Representative revenue-generating activities", "col_header": "", "value": "53.8", "source": "pdf_table"},
    ]
    nodes = build_nodes("revenue", candidates, period="2022")
    best = select_best("revenue", nodes, min_score=confidence_threshold("revenue"))
    assert best is None
