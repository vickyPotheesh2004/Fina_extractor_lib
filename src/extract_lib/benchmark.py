from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

from .pipeline import extract_metric_from_candidates


@dataclass
class BenchmarkCase:
    metric: str
    expected: Optional[float]
    candidates: List[Dict]
    period: str = ""


def run_benchmark(cases: Iterable[BenchmarkCase], strict: bool = True) -> Dict[str, float]:
    total = 0
    correct = 0
    abstain = 0
    for case in cases:
        total += 1
        r = extract_metric_from_candidates(case.metric, case.candidates, period=case.period, strict=strict)
        if not r.valid:
            abstain += 1
            if case.expected is None:
                correct += 1
            continue
        if case.expected is not None and float(r.value) == float(case.expected):
            correct += 1

    accuracy = (correct / total) if total else 0.0
    abstain_rate = (abstain / total) if total else 0.0
    return {
        "total": float(total),
        "correct": float(correct),
        "accuracy": round(accuracy, 6),
        "abstain_rate": round(abstain_rate, 6),
    }
