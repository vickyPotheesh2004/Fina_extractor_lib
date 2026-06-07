from extract_lib.pipeline import extract_metric_from_candidates, extract_metrics


def test_pipeline_extract_metric_from_candidates():
    candidates = [
        {"row_header": "Net sales", "col_header": "2022", "value": "34,229", "source": "pdf_table"},
        {"row_header": "Revenue, net", "col_header": "2022", "value": "34229", "source": "ixbrl"},
    ]
    r = extract_metric_from_candidates("revenue", candidates, period="2022")
    assert r.valid
    assert r.value == 34229.0
    assert r.source == "ixbrl"
    assert len(r.candidates) >= 1


def test_pipeline_batch_extract_metrics():
    candidates = [
        {"row_header": "Net sales", "col_header": "2022", "value": "34,229", "source": "pdf_table"},
        {"row_header": "Cost of sales", "col_header": "2022", "value": "19,232", "source": "pdf_table"},
    ]
    out = extract_metrics(["revenue", "cogs"], candidates, period="2022")
    assert "revenue" in out and "cogs" in out
    assert out["revenue"].valid
    assert out["cogs"].valid


def test_pipeline_emits_trace_in_candidates():
    candidates = [
        {"row_header": "Net sales", "col_header": "2022", "value": "34,229", "source": "pdf_table"},
    ]
    r = extract_metric_from_candidates("revenue", candidates, period="2022", strict=True)
    assert r.valid
    assert isinstance(r.candidates, list)
    assert "trace_id" in r.candidates[0]
