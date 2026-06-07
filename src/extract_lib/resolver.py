from __future__ import annotations

from typing import Dict, List

from .base import ExtractResult, extractor
from .normalize.number import norm_number
from .synonyms import METRIC_SYNONYMS


@extractor("reject_decoy", "Decoy Rejecter", "resolve", "Reject cells that match anti-patterns.")
def reject_decoy(metric: str, cell: Dict) -> bool:
    syn = METRIC_SYNONYMS.get(metric, {})
    rh = str(cell.get("row_header", "")).lower().strip()
    if not rh:
        return True
    for bad in syn.get("anti", []):
        if bad in rh:
            return True
    return False


@extractor("score_cell", "Cell Scorer", "resolve", "Score how well a cell matches a metric.")
def score_cell(metric: str, cell: Dict, period: str = "") -> float:
    syn = METRIC_SYNONYMS.get(metric, {})
    rh = str(cell.get("row_header", "")).lower().strip()
    if not rh:
        return 0.0

    if reject_decoy(metric, cell):
        return 0.0

    score = 0.0
    for good in syn.get("positive", []):
        if good == rh:
            score = max(score, 1.0)
        elif good in rh and len(rh) < len(good) + 15:
            score = max(score, 0.6)
        elif good in rh:
            score = max(score, 0.3)

    if score == 0.0:
        return 0.0

    val = norm_number(str(cell.get("value", "")))
    if val is None:
        return 0.0
    if abs(val) < syn.get("value_min", 0.0):
        return 0.0

    if period and period.lower() in str(cell.get("col_header", "")).lower():
        score += 0.3

    return score


@extractor("resolve_metric", "Metric Cell Resolver", "resolve", "Return best cell for a metric.")
def resolve_metric(metric: str, cells: List[Dict], period: str = "") -> ExtractResult:
    scored = []
    for cell in cells:
        s = score_cell(metric, cell, period)
        if s > 0:
            scored.append((s, cell))

    if not scored:
        return ExtractResult(metric_id=metric, value=None, valid=False, error="no cell matched", confidence=0.0)

    scored.sort(key=lambda x: x[0], reverse=True)
    best_score, best = scored[0]
    if best_score < 0.5:
        return ExtractResult(metric_id=metric, value=None, valid=False, error="low confidence", confidence=best_score)
    val = norm_number(str(best.get("value", "")))

    return ExtractResult(
        metric_id=metric,
        value=val,
        raw_value=str(best.get("value", "")),
        row_header=best.get("row_header", ""),
        col_header=best.get("col_header", ""),
        page=best.get("page"),
        table_number=best.get("table_number"),
        source="pdf_table",
        confidence=min(best_score, 1.0),
        valid=val is not None,
        candidates=[{"score": s, "row": c.get("row_header", ""), "val": c.get("value", "")} for s, c in scored[:5]],
    )
