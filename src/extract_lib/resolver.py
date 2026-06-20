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

    # FIX-v13 (2026-06-07): magnitude-aware selection.
    # For big balance-sheet / income-statement metrics the correct cell is
    # almost always the LARGEST plausible value. The old code picked the
    # highest synonym-match score and broke ties by list order, so a stray
    # "net sales = 1.0" per-share cell beat the real $34,229M revenue.
    # Now: among candidates within 0.3 of the top score, prefer the one with
    # the largest absolute value (balance-sheet dominance).
    def _cell_abs_value(c: Dict) -> float:
        v = norm_number(str(c.get("value", "")))
        return abs(v) if v is not None else 0.0

    if metric in _MAGNITUDE_METRICS:
        top_score = max(s for s, _ in scored)
        near_top = [(s, c) for s, c in scored if s >= top_score - 0.3]
        # FIX-v16: among near-top candidates, keep only those whose value is
        # in the plausible band, THEN pick the largest. This stops a garbage
        # concatenated cell ($2.9 trillion) from winning over the real value.
        in_band = [
            (s, c) for s, c in near_top
            if _in_plausible_band(metric, _cell_abs_value(c))
        ]
        pool = in_band if in_band else near_top
        pool.sort(key=lambda sc: _cell_abs_value(sc[1]), reverse=True)
        best_score, best = pool[0]
    else:
        scored.sort(key=lambda x: x[0], reverse=True)
        best_score, best = scored[0]

    if best_score < 0.5:
        return ExtractResult(metric_id=metric, value=None, valid=False, error="low confidence", confidence=best_score)
    val = norm_number(str(best.get("value", "")))

    # FIX-v13: final magnitude floor for mega metrics — reject absurd tiny
    # values that slipped through (e.g. revenue=1.0, ppe=63).
    if metric in _MEGA_VALUE_FLOORS and val is not None:
        if abs(val) < _MEGA_VALUE_FLOORS[metric]:
            # try the next-largest candidate that clears the floor
            for s, c in sorted(scored, key=lambda x: _cell_abs_value(x[1]), reverse=True):
                cv = norm_number(str(c.get("value", "")))
                if cv is not None and abs(cv) >= _MEGA_VALUE_FLOORS[metric]:
                    best, val, best_score = c, cv, s
                    break
            else:
                return ExtractResult(metric_id=metric, value=None, valid=False,
                                     error="all candidates below magnitude floor",
                                     confidence=best_score)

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


# FIX-v13: metrics where the correct cell is the LARGEST plausible value.
_MAGNITUDE_METRICS = {
    "revenue", "total_assets", "total_liabilities", "shareholders_equity",
    "ppe", "cogs", "current_assets", "current_liabilities", "long_term_debt",
    "goodwill", "net_income", "operating_income", "gross_profit",
    "operating_cash_flow", "capex", "inventory", "cash",
}

# FIX-v13: hard magnitude floors ($M) for large-cap 10-K filings.
# These reject absurd tiny picks (revenue=1.0, ppe=63) while staying low
# enough for mid-cap companies in the benchmark.
_MEGA_VALUE_FLOORS = {
    "revenue": 50.0,
    "total_assets": 50.0,
    "total_liabilities": 50.0,
    "shareholders_equity": 20.0,
    "ppe": 20.0,
    "cogs": 20.0,
    "current_assets": 20.0,
    "current_liabilities": 20.0,
    "goodwill": 5.0,
}

# FIX-v16 (2026-06-09): UPPER plausibility ceilings ($M). The old "pick the
# largest value" logic let a garbage concatenated cell (e.g. Adobe OCF read
# as $2,912,853 million = $2.9 trillion-million) beat the real $2,913M value.
# No real 10-K line item exceeds ~$1,000,000M ($1T). Anything above its
# ceiling is a parsing artifact (concatenated cells, merged columns) and is
# rejected. Values are in millions.
_VALUE_CEILINGS = {
    "revenue":            800_000.0,   # Walmart ~$600B = 600,000M
    "total_assets":     4_000_000.0,   # big banks can be huge
    "total_liabilities":4_000_000.0,
    "shareholders_equity":800_000.0,
    "ppe":                500_000.0,
    "cogs":               700_000.0,
    "current_assets":   1_000_000.0,
    "current_liabilities":1_000_000.0,
    "long_term_debt":     500_000.0,
    "goodwill":           300_000.0,
    "net_income":         200_000.0,   # Apple ~$100B = 100,000M
    "operating_income":   200_000.0,
    "gross_profit":       400_000.0,
    "operating_cash_flow":200_000.0,
    "capex":              150_000.0,
    "inventory":          200_000.0,
    "cash":               300_000.0,
}


def _in_plausible_band(metric: str, val: float) -> bool:
    """FIX-v16: value must be within [floor, ceiling] for the metric."""
    if val is None:
        return False
    av = abs(val)
    floor   = _MEGA_VALUE_FLOORS.get(metric, 0.0)
    ceiling = _VALUE_CEILINGS.get(metric, float("inf"))
    return floor <= av <= ceiling
