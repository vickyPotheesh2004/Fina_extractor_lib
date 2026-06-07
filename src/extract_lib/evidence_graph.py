from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from .guardrails import in_bounds, period_match
from .normalize.number import norm_number
from .resolver import score_cell


@dataclass
class EvidenceNode:
    source: str
    row_header: str
    col_header: str
    raw_value: str
    value: Optional[float]
    score: float
    page: Optional[int] = None
    table_number: Optional[int] = None


def build_nodes(metric: str, candidates: List[Dict], period: str = "") -> List[EvidenceNode]:
    nodes: List[EvidenceNode] = []
    for c in candidates:
        value = norm_number(c.get("value"))
        if value is None:
            continue
        s = score_cell(metric, c, period=period)
        if period_match(period, str(c.get("col_header", ""))):
            s += 0.2
        if str(c.get("source", "")) == "ixbrl":
            s += 0.2
        nodes.append(
            EvidenceNode(
                source=str(c.get("source", "unknown")),
                row_header=str(c.get("row_header", "")),
                col_header=str(c.get("col_header", "")),
                raw_value=str(c.get("value", "")),
                value=value,
                score=max(0.0, s),
                page=c.get("page"),
                table_number=c.get("table_number"),
            )
        )
    return nodes


def consensus_support(nodes: List[EvidenceNode], tolerance_ratio: float = 0.02) -> None:
    for i, node in enumerate(nodes):
        if node.value is None:
            continue
        support = 0.0
        for j, other in enumerate(nodes):
            if i == j or other.value is None:
                continue
            denom = max(abs(node.value), 1.0)
            rel = abs(node.value - other.value) / denom
            if rel <= tolerance_ratio:
                support += 0.25
        node.score += support


def select_best(metric: str, nodes: List[EvidenceNode], min_score: float, bounds: Optional[Dict] = None) -> Optional[EvidenceNode]:
    if not nodes:
        return None
    consensus_support(nodes)
    ranked = sorted(nodes, key=lambda n: n.score, reverse=True)
    best = ranked[0]
    if best.value is None or best.score < min_score:
        return None
    if not in_bounds(metric, best.value, bounds=bounds):
        return None
    return best
