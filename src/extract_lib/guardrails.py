from __future__ import annotations

from typing import Dict, Optional, Tuple


METRIC_CONFIDENCE_THRESHOLDS: Dict[str, float] = {
    "revenue": 0.65,
    "cogs": 0.60,
    "net_income": 0.65,
}


def confidence_threshold(metric: str, default: float = 0.55) -> float:
    return METRIC_CONFIDENCE_THRESHOLDS.get(metric, default)


def in_bounds(metric: str, value: Optional[float], bounds: Optional[Dict[str, Tuple[float, float]]] = None) -> bool:
    if value is None:
        return False
    if not bounds or metric not in bounds:
        return True
    low, high = bounds[metric]
    return low <= value <= high


def period_match(period: str, col_header: str) -> bool:
    if not period:
        return True
    return period.lower() in str(col_header or "").lower()
