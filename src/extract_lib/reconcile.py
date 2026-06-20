"""
extract_lib/reconcile.py
Accounting-identity reconciliation verifier (babe's verify-layer idea).
Checks extracted financial values against the laws of accounting and flags
violations. A smoke detector for wrong-cell picks, not a completeness proof.
100% deterministic. No LLM, no network.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

_REL_TOL = 0.02
_ABS_TOL = 1.0


@dataclass
class ReconcileFlag:
    rule:     str
    severity: str
    message:  str
    metrics:  List[str] = field(default_factory=list)


@dataclass
class ReconcileReport:
    ok:      bool
    flags:   List[ReconcileFlag] = field(default_factory=list)
    checked: int = 0

    @property
    def hard_flags(self):
        return [f for f in self.flags if f.severity == "HARD"]

    @property
    def soft_flags(self):
        return [f for f in self.flags if f.severity == "SOFT"]


def _get(values, key):
    v = values.get(key)
    if v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _approx_le(a, b):
    return a <= b * (1.0 + _REL_TOL) + _ABS_TOL


def _approx_eq(a, b):
    if abs(a - b) <= _ABS_TOL:
        return True
    denom = max(abs(a), abs(b), 1.0)
    return abs(a - b) / denom <= _REL_TOL


def reconcile(values: Dict[str, Optional[float]]) -> ReconcileReport:
    flags = []
    checked = 0

    ta   = _get(values, "total_assets")
    tl   = _get(values, "total_liabilities")
    se   = _get(values, "shareholders_equity")
    ca   = _get(values, "current_assets")
    cl   = _get(values, "current_liabilities")
    ppe  = _get(values, "ppe")
    cash = _get(values, "cash")
    rev  = _get(values, "revenue")
    cogs = _get(values, "cogs")
    gp   = _get(values, "gross_profit")
    ni   = _get(values, "net_income")

    if ta is not None and tl is not None and se is not None:
        checked += 1
        if not _approx_eq(ta, tl + se):
            flags.append(ReconcileFlag("balance_sheet_balances", "HARD",
                f"Assets ({ta:,.0f}) != Liab ({tl:,.0f}) + Equity ({se:,.0f}) = {tl+se:,.0f}",
                ["total_assets", "total_liabilities", "shareholders_equity"]))

    if ca is not None and ta is not None:
        checked += 1
        if not _approx_le(ca, ta):
            flags.append(ReconcileFlag("current_assets_le_total", "HARD",
                f"current_assets ({ca:,.0f}) > total_assets ({ta:,.0f})",
                ["current_assets", "total_assets"]))

    if cl is not None and tl is not None:
        checked += 1
        if not _approx_le(cl, tl):
            flags.append(ReconcileFlag("current_liabilities_le_total", "HARD",
                f"current_liabilities ({cl:,.0f}) > total_liabilities ({tl:,.0f})",
                ["current_liabilities", "total_liabilities"]))

    if ppe is not None and ta is not None:
        checked += 1
        if not _approx_le(ppe, ta):
            flags.append(ReconcileFlag("ppe_le_total_assets", "HARD",
                f"ppe ({ppe:,.0f}) > total_assets ({ta:,.0f})",
                ["ppe", "total_assets"]))

    if cash is not None and ca is not None:
        checked += 1
        if not _approx_le(cash, ca):
            flags.append(ReconcileFlag("cash_le_current_assets", "SOFT",
                f"cash ({cash:,.0f}) > current_assets ({ca:,.0f})",
                ["cash", "current_assets"]))

    if gp is not None and rev is not None and cogs is not None:
        checked += 1
        if not _approx_eq(gp, rev - cogs):
            flags.append(ReconcileFlag("gross_profit_identity", "SOFT",
                f"gross_profit ({gp:,.0f}) != revenue - cogs = {rev-cogs:,.0f}",
                ["gross_profit", "revenue", "cogs"]))

    if cogs is not None and rev is not None:
        checked += 1
        if not _approx_le(cogs, rev):
            flags.append(ReconcileFlag("cogs_le_revenue", "HARD",
                f"cogs ({cogs:,.0f}) > revenue ({rev:,.0f})",
                ["cogs", "revenue"]))

    if ni is not None and rev is not None:
        checked += 1
        if ni > rev * (1.0 + _REL_TOL) + _ABS_TOL:
            flags.append(ReconcileFlag("net_income_le_revenue", "HARD",
                f"net_income ({ni:,.0f}) > revenue ({rev:,.0f})",
                ["net_income", "revenue"]))

    hard = any(f.severity == "HARD" for f in flags)
    return ReconcileReport(ok=not hard, flags=flags, checked=checked)


def explain(report: ReconcileReport) -> str:
    if report.checked == 0:
        return "reconcile: no identities applicable"
    if report.ok and not report.flags:
        return f"reconcile: PASS ({report.checked} checked, 0 flags)"
    parts = [f"reconcile: {len(report.hard_flags)} HARD, {len(report.soft_flags)} SOFT ({report.checked} checked)"]
    for f in report.flags:
        parts.append(f"  [{f.severity}] {f.rule}: {f.message}")
    return "\n".join(parts)


if __name__ == "__main__":
    good = {"total_assets":100000.0,"total_liabilities":60000.0,"shareholders_equity":40000.0,
            "current_assets":30000.0,"current_liabilities":20000.0,"ppe":25000.0,
            "revenue":50000.0,"cogs":30000.0,"gross_profit":20000.0,"net_income":8000.0}
    print("Case 1 (clean):", "PASS" if reconcile(good).ok else "FAIL")
    print(explain(reconcile(good)), "\n")

    bad = dict(good); bad["current_liabilities"] = 80000.0
    print("Case 2 (CL>TL):", "PASS" if reconcile(bad).ok else "FAIL (correctly flagged)")
    print(explain(reconcile(bad)), "\n")

    bad2 = dict(good); bad2["total_assets"] = 200000.0
    print("Case 3 (unbalanced):", "PASS" if reconcile(bad2).ok else "FAIL (correctly flagged)")
    print(explain(reconcile(bad2)), "\n")

    bad3 = {"revenue":5000.0,"net_income":2912853.0}
    print("Case 4 (NI>>Rev):", "PASS" if reconcile(bad3).ok else "FAIL (correctly flagged)")
    print(explain(reconcile(bad3)))