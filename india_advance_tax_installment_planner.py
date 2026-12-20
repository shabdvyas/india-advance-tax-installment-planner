#!/usr/bin/env python3
"""
India Advance Tax Installment Planner
Plans the four advance-tax instalments (15 Jun / 15 Sep / 15 Dec / 15 Mar) with cumulative targets, shortfall interest estimates and a payment calendar.

Author: Shabd Vyas — AI Engineer
Website: https://shabdvyas.in
LinkedIn: https://www.linkedin.com/in/shabdvyas

Stdlib only. Run `python3 india_advance_tax_installment_planner.py` for a non-interactive demo.
Note: educational estimate only, not tax advice. Verify current rules before paying.
"""
from __future__ import annotations

import argparse
import math
import statistics
from dataclasses import dataclass, field
from typing import Iterable, Sequence


# ---------------------------------------------------------------------------
# Small shared helpers (kept dependency-free on purpose)
# ---------------------------------------------------------------------------

def clamp(value: float, low: float, high: float) -> float:
    """Return *value* limited to the inclusive [low, high] range."""
    return max(low, min(high, value))


def pct(part: float, whole: float) -> float:
    """Percentage of *part* in *whole*; 0.0 when whole is zero."""
    return 0.0 if whole == 0 else 100.0 * part / whole


def inr(amount: float) -> str:
    """Format an amount in Indian style, e.g. Rs 12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = int(round(abs(amount)))
    s = str(whole)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"{sign}Rs {s}"


def num(value: float, digits: int = 1) -> str:
    """Compact number formatting without trailing noise."""
    return f"{value:,.{digits}f}"


def bar(label: str, value: float, maximum: float, width: int = 28) -> str:
    """One ASCII bar row, scaled against *maximum*."""
    filled = 0 if maximum <= 0 else int(round(width * clamp(value / maximum, 0, 1)))
    return f"  {label:<26} {'#' * filled}{'.' * (width - filled)} {num(value)}"


def score_band(score: float) -> str:
    """Human label for a 0-100 score."""
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Good"
    if score >= 55:
        return "Fair - room to improve"
    if score >= 40:
        return "Needs attention"
    return "Action needed"


def mean(values: Sequence[float]) -> float:
    return statistics.fmean(values) if values else 0.0


def median(values: Sequence[float]) -> float:
    return statistics.median(values) if values else 0.0


@dataclass
class Report:
    """Structured result returned by analyze()."""

    title: str
    rows: list[tuple[str, str]] = field(default_factory=list)
    chart: list[tuple[str, float]] = field(default_factory=list)
    score: float = 0.0
    recommendations: list[str] = field(default_factory=list)

    def render(self) -> str:
        lines = ["=" * 68, self.title, "=" * 68]
        for key, value in self.rows:
            lines.append(f"  {key:<34} {value}")
        if self.chart:
            lines.append("-" * 68)
            top = max(v for _, v in self.chart) or 1.0
            lines.extend(bar(k, v, top) for k, v in self.chart)
        lines.append("-" * 68)
        lines.append(f"  Overall score: {self.score:.0f}/100  ({score_band(self.score)})")
        if self.recommendations:
            lines.append("  Recommendations:")
            lines.extend(f"   - {r}" for r in self.recommendations)
        return "\n".join(lines)


def validate_positive(**values: float) -> None:
    """Raise ValueError naming the first non-positive input."""
    for name, value in values.items():
        if value is None or (isinstance(value, (int, float)) and value < 0):
            raise ValueError(f"{name} must not be negative, got {value!r}")


DUE_DATES = [("15 Jun", 0.15), ("15 Sep", 0.45), ("15 Dec", 0.75), ("15 Mar", 1.00)]


def analyze(estimated_tax: float = 240000, tds_credit: float = 60000,
            paid_so_far: float = 20000, current_instalment: int = 2) -> Report:
    """Estimate instalments still due for the financial year.

    estimated_tax: total expected tax liability for the year (Rs).
    tds_credit:    TDS/TCS already deducted (counts as tax paid).
    paid_so_far:   advance tax already deposited via challan.
    current_instalment: which instalment is next (1-4).
    """
    validate_positive(estimated_tax=estimated_tax, tds_credit=tds_credit,
                      paid_so_far=paid_so_far)
    if not 1 <= current_instalment <= 4:
        raise ValueError("current_instalment must be 1..4")
    net = max(0.0, estimated_tax - tds_credit)
    rows, chart, recs = [], [], []
    cumulative_paid = paid_so_far
    total_interest = 0.0
    for i, (label, fraction) in enumerate(DUE_DATES, start=1):
        target = net * fraction
        due_now = max(0.0, target - cumulative_paid)
        status = "paid/covered" if due_now == 0 else "due"
        if i < current_instalment and due_now > 0:
            months_late = 3 * (current_instalment - i)
            interest = due_now * 0.01 * months_late
            total_interest += interest
            status = f"shortfall, ~{inr(interest)} interest"
        rows.append((f"Instalment {i} ({label}, {fraction:.0%})",
                     f"target {inr(target)} | pay {inr(due_now)} | {status}"))
        chart.append((f"By {label}", target))
        if i >= current_instalment:
            cumulative_paid += due_now
    rows += [("Estimated tax liability", inr(estimated_tax)),
             ("Less: TDS credit", inr(tds_credit)),
             ("Net advance tax payable", inr(net)),
             ("Estimated shortfall interest", inr(total_interest))]
    covered = pct(tds_credit + paid_so_far, estimated_tax)
    score = clamp(covered, 0, 100)
    if net == 0:
        recs.append("TDS already covers the estimate - no advance tax needed.")
    if total_interest > 0:
        recs.append("Pay the shortfall now; interest grows ~1% per month.")
    monthly = net / 12
    recs.append(f"Set aside about {inr(monthly)}/month to stay ahead of due dates.")
    recs.append("Verify current-year rules/rates on incometax.gov.in before paying.")
    return Report("Advance tax instalment plan", rows, chart, score, recs)


def demo_reports() -> list[Report]:
    return [analyze(),
            analyze(estimated_tax=95000, tds_credit=90000, paid_so_far=0,
                    current_instalment=1),
            analyze(estimated_tax=600000, tds_credit=0, paid_so_far=30000,
                    current_instalment=3)]

def demo() -> None:
    """Run built-in example scenarios (no keyboard input needed)."""
    print("India Advance Tax Installment Planner - demo scenarios\n")
    for report in demo_reports():
        print(report.render())
        print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Plans the four advance-tax instalments (15 Jun / 15 Sep / 15 Dec / 15 Mar) with cumulative targets, shortfall interest estimates and a payment calendar.")
    parser.add_argument("--demo", action="store_true",
                        help="run the built-in demo (this is also the default)")
    parser.parse_args()
    demo()


if __name__ == "__main__":
    main()
