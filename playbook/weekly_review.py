#!/usr/bin/env python3
"""Weekly business review tables (R14), with every number from the fintech-data server (R2).

    python playbook/weekly_review.py --week 44

Prints markdown for a review held just after that week ends. It only uses what was knowable
then: signups get 28 days to activate, and card disputes get 45 days to arrive.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mcp" / "fintech-data"))
from server import LAST_WEEK, WEEK0, decompose_change, query_metric  # noqa: E402

COHORT_LAG = 4  # weeks for a signup cohort to finish activating (28 days)
DISPUTE_LAG = 7  # weeks for disputes on a week's transactions to arrive (45 days)
# Alert limits. Illustrative: set your own before you look at the data.
KYC_FLOOR, KYC_MIN_N = 0.60, 30
DISPUTE_CEILING, DISPUTE_MIN_N = 0.01, 100
FIRST_WEEK = DISPUTE_LAG + 3

TRADING = [
    ("Signups", "signups"),
    ("Transactions", "transactions"),
    ("Volume", "volume_gbp"),
    ("Revenue", "revenue_gbp"),
    ("Contribution", "contribution_gbp"),
    ("Contribution per transaction", "contribution_per_transaction_gbp"),
]
FUNNEL = [
    ("Submitted KYC", "kyc_submit_rate"),
    ("KYC approved", "kyc_approval_rate"),
    ("First deposit", "deposit_rate"),
    ("First transfer", "first_transfer_rate"),
    ("**Activated** (transfer ÷ signup)", "activation_rate"),
]


def pct(x: float) -> str:
    return f"{x:.1%}"


def points(x: float) -> str:
    return f"{x * 100:+.1f}pp"


def amount(x: float, unit: str) -> str:
    if unit != "gbp":
        return f"{x:,}"
    sign = "-" if x < 0 else ""
    return f"{sign}£{abs(x):,.2f}" if abs(x) < 100 else f"{sign}£{abs(x):,.0f}"


def day(week: int, offset: int = 0) -> str:
    d = date.fromisoformat(WEEK0) + timedelta(weeks=week, days=offset)
    return f"{d.day} {d:%b %Y}"


def table(head: list[str], rows: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(r) + " |" for r in [head, ["---"] * len(head), *rows]]


def alerts(week: int) -> list[list[str]]:
    out = []
    kyc = query_metric(
        "kyc_approval_rate",
        group_by=["segment", "country"],
        weeks=[week - COHORT_LAG, week - COHORT_LAG],
    )
    for r in kyc["rows"]:
        if r["n"] >= KYC_MIN_N and r["value"] < KYC_FLOOR:
            who = f"{r['country']} {r['segment'].replace('_', ' ')}"
            out.append(["KYC approval", who, pct(r["value"]), f"{r['n']} applicants"])
    corridors = query_metric(
        "contribution_per_transaction_gbp",
        group_by=["corridor"],
        filters={"type": ["fx_transfer"]},
        weeks=[week, week],
    )
    for r in corridors["rows"]:
        if r["value"] < 0:
            value = amount(r["value"], "gbp")
            out.append(["Losing money", r["corridor"], value, f"{r['n']} transfers"])
    last = week - DISPUTE_LAG
    disputes = query_metric("dispute_rate", group_by=["partner_id"], weeks=[last - 3, last])
    for r in disputes["rows"]:
        if r["n"] >= DISPUTE_MIN_N and r["value"] > DISPUTE_CEILING:
            out.append(["Card disputes", r["partner_id"], pct(r["value"]), f"{r['n']} payments"])
    return out


def review(week: int) -> str:
    cohort, last = week - COHORT_LAG, week - DISPUTE_LAG
    before = [cohort - 4, cohort - 1]
    lines = [
        f"### Trading: week {week} ({day(week)} to {day(week, 6)}) against week {week - 1}",
        "",
    ]
    rows = []
    for name, metric in TRADING:
        q = query_metric(metric, weeks=[week, week], baseline_weeks=[week - 1, week - 1])
        r = q["rows"][0]
        rows.append([name, amount(r["value"], q["unit"]), amount(r["baseline_value"], q["unit"])])
        rows[-1].append(f"{r['relative_change']:+.1%}")
    lines += table(["Measure", "This week", "Last week", "Change"], rows)

    lines += ["", f"### Onboarding: week {cohort} signups against weeks {before[0]} to {before[1]}"]
    lines += ["", f"Week {cohort} is the newest group that has had 28 days to activate.", ""]
    rows = []
    for name, metric in FUNNEL:
        r = query_metric(metric, weeks=[cohort, cohort], baseline_weeks=before)["rows"][0]
        rows.append([name, pct(r["value"]), pct(r["baseline_value"]), points(r["change"])])
    lines += table(["Step", f"Week {cohort}", "Before", "Change"], rows)

    d = decompose_change("activation_rate", "channel", [cohort, cohort], before)
    lines += ["", "### Why activation moved, by channel", ""]
    lines += [
        f"Total {points(d['change'])}: who signed up {points(d['mix_effect'])}, how each channel "
        f"performed {points(d['rate_effect'])}, both together {points(d['interaction_effect'])}.",
        "",
    ]
    rows = [
        [s["segment"].replace("_", " "), pct(s["baseline_share"]), pct(s["share"])]
        + [pct(s["baseline_rate"]), pct(s["rate"])]
        for s in d["segments"]
    ]
    head = ["Channel", "Share of signups before", "Share now", "Activation before", "Now"]
    lines += table(head, rows)

    lines += ["", "### Alerts", ""]
    found = alerts(week)
    lines += table(["Alert", "Where", "Value", "Based on"], found) if found else ["None."]
    lines += [
        "",
        f"Limits: KYC approval under {KYC_FLOOR:.0%} with at least {KYC_MIN_N} applicants (week "
        f"{cohort} signups); any currency route losing money per transfer (week {week}); card "
        f"disputes over {DISPUTE_CEILING:.0%} by partner with at least {DISPUTE_MIN_N} payments "
        f"(weeks {last - 3} to {last}, the latest with all disputes in).",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--week", type=int, required=True, help=f"{FIRST_WEEK} to {LAST_WEEK}")
    a = ap.parse_args()
    if not FIRST_WEEK <= a.week <= LAST_WEEK:
        ap.error(f"--week must be from {FIRST_WEEK} to {LAST_WEEK}")
    sys.stdout.reconfigure(encoding="utf-8")
    print(review(a.week), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
