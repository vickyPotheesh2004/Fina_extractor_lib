from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ExtractResult:
    value: Any
    metric_id: str
    raw_value: str = ""
    unit: str = ""
    scale: float = 1.0
    period: str = ""
    page: Optional[int] = None
    table_number: Optional[int] = None
    row_header: str = ""
    col_header: str = ""
    source: str = ""
    confidence: float = 0.0
    valid: bool = True
    error: Optional[str] = None
    candidates: List[Dict[str, Any]] = field(default_factory=list)


RUNTIME_EXTRACTOR_REGISTRY: Dict[str, Dict[str, Any]] = {}


def extractor(eid: str, name: str, kind: str, description: str = ""):
    def _wrap(fn):
        RUNTIME_EXTRACTOR_REGISTRY[eid] = {
            "fn": fn,
            "name": name,
            "kind": kind,
            "description": description,
            "inputs": list(fn.__code__.co_varnames[: fn.__code__.co_argcount]),
        }
        return fn

    return _wrap


def build_extract(metric_id: str, value: Any, **kw: Any) -> ExtractResult:
    return ExtractResult(metric_id=metric_id, value=value, **kw)
