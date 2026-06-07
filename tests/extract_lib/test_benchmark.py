from extract_lib.benchmark import BenchmarkCase, run_benchmark


def test_benchmark_reports_accuracy():
    cases = [
        BenchmarkCase(
            metric="revenue",
            expected=34229.0,
            period="2022",
            candidates=[
                {"row_header": "Net sales", "col_header": "2022", "value": "34,229", "source": "pdf_table"},
            ],
        ),
        BenchmarkCase(
            metric="revenue",
            expected=None,
            period="2022",
            candidates=[
                {"row_header": "Representative revenue-generating activities", "col_header": "", "value": "53.8", "source": "pdf_table"},
            ],
        ),
    ]
    out = run_benchmark(cases, strict=True)
    assert out["total"] == 2.0
    assert out["correct"] == 2.0
    assert out["accuracy"] == 1.0
