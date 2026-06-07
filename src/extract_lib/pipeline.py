from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
from typing import Dict, Iterable, List, Optional
from uuid import uuid4

from .base import ExtractResult
from .evidence_graph import build_nodes, select_best
from .guardrails import confidence_threshold


def extract_metric_from_candidates(
    metric: str,
    candidates: List[Dict],
    period: str = "",
    bounds: Optional[Dict] = None,
    strict: bool = True,
) -> ExtractResult:
    trace_id = f"trace_{uuid4().hex[:12]}"
    nodes = build_nodes(metric, candidates, period=period)
    threshold = confidence_threshold(metric) if strict else 0.4
    best = select_best(metric, nodes, min_score=threshold, bounds=bounds)
    sorted_nodes = sorted(nodes, key=lambda n: n.score, reverse=True)
    trace = {
        "trace_id": trace_id,
        "metric": metric,
        "period": period,
        "strict": strict,
        "threshold": threshold,
        "created_at_utc": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "candidate_count": len(nodes),
    }

    if best is None:
        trace["status"] = "abstain"
        return ExtractResult(
            metric_id=metric,
            value=None,
            valid=False,
            error="no high-confidence consensus",
            candidates=[trace] + [asdict(n) for n in sorted_nodes[:5]],
        )

    trace["status"] = "selected"
    trace["selected_source"] = best.source
    trace["selected_score"] = round(best.score, 4)
    return ExtractResult(
        metric_id=metric,
        value=best.value,
        raw_value=best.raw_value,
        period=period,
        row_header=best.row_header,
        col_header=best.col_header,
        page=best.page,
        table_number=best.table_number,
        source=best.source,
        confidence=min(best.score, 1.0),
        valid=True,
        candidates=[trace] + [asdict(n) for n in sorted_nodes[:5]],
    )


def extract_metrics(
    metrics: Iterable[str],
    candidates: List[Dict],
    period: str = "",
    bounds: Optional[Dict] = None,
    strict: bool = True,
) -> Dict[str, ExtractResult]:
    out: Dict[str, ExtractResult] = {}
    for m in metrics:
        out[m] = extract_metric_from_candidates(m, candidates, period=period, bounds=bounds, strict=strict)
    return out
