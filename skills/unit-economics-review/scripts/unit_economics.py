#!/usr/bin/env python3
"""Does a customer pay back what they cost? From a few figures, or from a CSV export.

From figures, per customer. Name each line; repeat a flag for more lines:
    python unit_economics.py --cac ads=28 --cac kyc=2 --activation 0.4 \\
        --revenue fx=4 --revenue plan=3 --cost processing=1.5 --churn 0.05

--cac           one-off cost to win one customer (or one signup, if you give --activation)
--activation    share of signups who become active customers, e.g. 0.4
--revenue       earned from one active customer per month
--cost          cost of serving one active customer per month, losses included
--churn         share of active customers lost per month, e.g. 0.05 (or --yearly-churn)
--months        how far ahead to count (default 36)

From a CSV with one row per customer, or per group with a --count column:
    python unit_economics.py data.csv                       # lists the columns, never the rows
    python unit_economics.py data.csv --by partner --cac acquisition_cost \\
        --revenue fx_revenue --revenue plan_fees --cost transaction_costs --cost dispute_losses

--when          signup date column: flags groups whose customers are too new to compare
--before        with --when: only count customers who signed up before this date

Leave out what you don't know: it prints what's missing. Stdlib only.
"""

from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from datetime import date

SHOCK = 0.20
MAX_GROUPS = 60
BIG_COST = 0.05  # a cost worth pointing out takes at least this share of a group's revenue


def money(x: float) -> str:
    return f"{'-' if round(x, 2) < 0 else ''}{abs(x):,.2f}"


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


# --- From figures -------------------------------------------------------------------------------


def active_months(churn: float, months: int) -> float:
    """Months of activity to expect from one customer: everyone in month 1, then churn."""
    return float(months) if churn == 0 else (1 - (1 - churn) ** months) / churn


def economics(cac: dict, revenue: dict, cost: dict, churn: float, activation=1.0, months=36):
    """Value and payback per signup. The three dicts map a line's name to its amount."""
    spend, monthly = sum(cac.values()), sum(revenue.values()) - sum(cost.values())
    value = activation * monthly * active_months(churn, months)
    earned = activation * monthly
    payback = next(
        (m for m in range(1, months + 1) if earned * active_months(churn, m) >= spend - 1e-9), None
    )
    ever = math.inf if churn == 0 and earned > 0 else earned / churn if churn else earned
    return {
        "cac": spend,
        "monthly": monthly,
        "margin": monthly / sum(revenue.values()) if sum(revenue.values()) else None,
        "value": value,
        "net": value - spend,
        "ratio": value / spend if spend else None,
        "payback_month": payback,
        "ever_pays_back": ever > spend,
    }


def _churn_limit(needed: float, months: int):
    """The highest churn that still gives `needed` active months, or None."""
    if needed > months:
        return None
    lo, hi = 0.0, 1.0
    if needed <= 1:
        return 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if active_months(mid, months) >= needed else (lo, mid)
    return lo


def sensitivity(cac, revenue, cost, churn, activation=1.0, months=36) -> list[dict]:
    """Each input made 20% worse on its own, plus the value at which it only just pays back."""
    base = economics(cac, revenue, cost, churn, activation, months)
    span, monthly, spend = active_months(churn, months), base["monthly"], base["cac"]
    spare = monthly - spend / (activation * span)  # monthly contribution above break-even
    out = []

    def add(name, now, worse, limit, kind, **changed):
        inputs = {"cac": cac, "revenue": revenue, "cost": cost, "churn": churn}
        inputs |= {"activation": activation, "months": months} | changed
        net = economics(**inputs)["net"]
        out.append(
            {"input": name, "now": now, "worse": worse, "net": net, "limit": limit, "kind": kind}
        )
        out[-1]["effect"] = net - base["net"]

    for k, v in cac.items():
        limit = v - spend + base["value"]
        add(
            k,
            v,
            v * (1 + SHOCK),
            limit if limit >= 0 else None,
            "at most",
            cac={**cac, k: v * (1 + SHOCK)},
        )
    for k, v in revenue.items():
        add(
            k,
            v,
            v * (1 - SHOCK),
            max(v - spare, 0.0),
            "at least",
            revenue={**revenue, k: v * (1 - SHOCK)},
        )
    for k, v in cost.items():
        limit = v + spare
        add(
            k,
            v,
            v * (1 + SHOCK),
            limit if limit >= 0 else None,
            "at most",
            cost={**cost, k: v * (1 + SHOCK)},
        )
    worse = min(1.0, churn * (1 + SHOCK))
    limit = _churn_limit(spend / (activation * monthly), months) if monthly > 0 else None
    add("churn", churn, worse, limit, "at most", churn=worse)
    if activation < 1:
        limit = spend / (monthly * span) if monthly > 0 else None
        limit = limit if limit is not None and limit <= 1 else None
        add(
            "activation",
            activation,
            activation * (1 - SHOCK),
            limit,
            "at least",
            activation=activation * (1 - SHOCK),
        )
    return sorted(out, key=lambda r: r["effect"])


def check_inputs(cac, revenue, cost, churn, activation, months):
    for flag, lines in (("cac", cac), ("revenue", revenue), ("cost", cost)):
        for name, v in lines.items():
            if v < 0:
                raise ValueError(f"--{flag} {name} can't be negative.")
    if not 0 <= churn <= 1:
        raise ValueError("--churn is a share between 0 and 1, e.g. 0.05 for 5% a month.")
    if not 0 < activation <= 1:
        raise ValueError("--activation is a share between 0 and 1, e.g. 0.4 for 40%.")
    if months < 1:
        raise ValueError("--months must be at least 1.")
    names = [*cac, *revenue, *cost]
    if len(names) != len(set(names)):
        raise ValueError("Give every line a different name, e.g. --revenue fx=4 --cost fx_cost=1.")


def report(cac, revenue, cost, churn, activation=1.0, months=36, yearly=False) -> str:
    check_inputs(cac, revenue, cost, churn, activation, months)
    e = economics(cac, revenue, cost, churn, activation, months)
    who = "signup" if activation < 1 else "customer"
    rows = sensitivity(cac, revenue, cost, churn, activation, months)
    flips = [r for r in rows if r["net"] < 0]
    if e["monthly"] <= 0:
        head = "LOSES MONEY ON EVERY ACTIVE CUSTOMER, before the cost of winning them. "
        head += "More customers make it worse."
    elif e["net"] >= 0 and flips:
        head = f"PAYS BACK in month {e['payback_month']}, BUT FRAGILE: "
        head += f"it stops paying back if {' or '.join(r['input'] for r in flips)} "
        head += f"{'is' if len(flips) == 1 else 'are'} {SHOCK:.0%} worse"
        head += " (each on its own)." if len(flips) > 1 else "."
    elif e["net"] >= 0:
        head = f"PAYS BACK in month {e['payback_month']}, and still does if any one input is "
        head += f"{SHOCK:.0%} worse."
    elif e["ever_pays_back"]:
        head = f"DOESN'T PAY BACK within {months} months. It would later, if nothing changes."
    else:
        head = "NEVER PAYS BACK on these inputs: customers leave before they've covered their cost."
    out = [f"VERDICT: {head}", "", f"Cost to win one {who}: {money(e['cac'])}"]
    if activation < 1:
        out.append(
            f"Cost to win one active customer: {money(e['cac'] / activation)} "
            f"(only {pct(activation)} of signups become active)"
        )
    margin = f" ({pct(e['margin'])} of revenue)" if e["margin"] is not None else ""
    out += [
        f"Contribution per active customer per month: {money(e['monthly'])}{margin}",
        f"Active months to expect in the first {months}: {active_months(churn, months):.1f}",
        f"Value of one {who} over {months} months: {money(e['value'])}",
        f"Left after the cost to win them: {money(e['net'])}",
    ]
    if e["ratio"] is not None:
        out.append(f"Value for each 1.00 spent: {money(e['ratio'])}")
    if e["monthly"] <= 0:
        out += ["", "Fix the monthly contribution first. Nothing else can make this pay back."]
    else:
        out += ["", f"What matters most (each input {SHOCK:.0%} worse, on its own):"]
        for r in rows:
            show = pct if r["input"] in ("churn", "activation") else money
            if r["input"] == "churn":
                show = lambda c: (  # noqa: E731
                    f"{pct(1 - (1 - c) ** 12)} a year" if yearly else f"{pct(c)} a month"
                )
            limit = "can't fix this alone"
            if r["limit"] is not None:
                limit = f"to break even it must be {r['kind']} {show(r['limit'])}"
            out.append(
                f"- {r['input']}: {show(r['now'])} to {show(r['worse'])} leaves "
                f"{money(r['net'])}; {limit}"
            )
    out += [
        "",
        "Assumes the same churn and the same contribution every month. Leaves out fixed costs, "
        "such as salaries, and the cost of money over time.",
    ]
    return "\n".join(out)


# --- From a CSV ---------------------------------------------------------------------------------


def number(cell, col: str, line: int) -> float:
    text = re.sub(r"[£$€,\s]", "", cell or "")
    if text.startswith("(") and text.endswith(")"):
        text = "-" + text[1:-1]
    if not text:
        return 0.0
    try:
        x = float(text)
    except ValueError:
        x = math.nan
    if not math.isfinite(x):
        raise ValueError(f"Column '{col}' has something that isn't a number on line {line}.")
    return x


def by_group(rows, by, cac, revenue, cost, count=None, when=None, before=None):
    """Totals per group, worst first. Returns (groups, notes). `cac` etc. are column names."""
    if not rows:
        raise ValueError("The file has no rows.")
    used = [*cac, *revenue, *cost]
    for c in [*used, *(x for x in (by, count, when) if x)]:
        if c not in rows[0]:
            raise ValueError(f"No column '{c}'. Columns: {', '.join(rows[0])}")
    if len(used) != len(set(used)):
        raise ValueError("Each column can only be used once.")
    if before and not when:
        raise ValueError("--before needs --when, the column with the signup date.")
    if before:
        try:
            before = date.fromisoformat(before).toordinal()
        except ValueError:
            raise ValueError("--before needs a date like 2025-07-01.") from None
    first, last = math.inf, 0
    totals: dict[str, dict] = {}
    blanks = dict.fromkeys(used, 0)
    days: dict[str, list] = {}
    for i, r in enumerate(rows, start=2):
        if when:
            try:
                day = date.fromisoformat((r[when] or "")[:10]).toordinal()
            except ValueError:
                raise ValueError(
                    f"Column '{when}' needs dates like 2025-03-31 (line {i})."
                ) from None
            first, last = min(first, day), max(last, day)
            if before and day >= before:
                continue
        g = (r[by] or "").strip() or "(blank)" if by else "all"
        t = totals.setdefault(g, {"count": 0.0, **dict.fromkeys(used, 0.0)})
        t["count"] += number(r[count], count, i) if count else 1
        for c in used:
            blanks[c] += not (r[c] or "").strip()
            t[c] += number(r[c], c, i)
        if when:
            days.setdefault(g, []).append(day)
    if before and before > last:
        raise ValueError(
            f"--before is after the last signup ({date.fromordinal(last)}), so it changes nothing. "
            f"Halfway is {date.fromordinal((first + last) // 2)}."
        )
    if not totals:
        raise ValueError("No customers signed up before that date.")
    if len(totals) > MAX_GROUPS:
        raise ValueError(f"'{by}' has {len(totals)} different values. Pick a column with fewer.")
    notes = [f"{n:,} blank cells in '{c}' were counted as 0." for c, n in blanks.items() if n]
    for c in (*cac, *cost):
        if sum(t[c] for t in totals.values()) < 0:
            notes.append(
                f"'{c}' holds negative numbers, so its sign was flipped to make it a cost."
            )
            for t in totals.values():
                t[c] = -t[c]
    out = []
    for g, t in totals.items():
        if t["count"] <= 0:
            raise ValueError(f"'{count}' must add up to more than 0 in every group.")
        spend = sum(t[c] for c in cac)
        earned = sum(t[c] for c in revenue) - sum(t[c] for c in cost)
        row = {"group": g, "count": t["count"], "cac": spend, "earned": earned}
        row |= {"net": earned - spend, "ratio": earned / spend if spend else None}
        row["halfway"] = date.fromordinal((first + last) // 2) if when else None
        row["revenue"] = sum(t[c] for c in revenue)
        row["costs"] = {c: t[c] for c in cost}
        row["age_days"] = last - sum(days[g]) / len(days[g]) if when else None
        out.append(row)
    return sorted(out, key=lambda r: (r["ratio"] is None, r["ratio"] or 0, r["net"])), notes


def too_new(groups: list[dict]) -> list[str]:
    """Groups whose customers are much newer than average, so not yet comparable."""
    mean = sum(g["age_days"] * g["count"] for g in groups) / sum(g["count"] for g in groups)
    return [g["group"] for g in groups if g["age_days"] < 0.75 * mean]


def heavy_costs(groups: list[dict]) -> list[str]:
    """Costs that take at least twice as much of one group's revenue as of everyone's."""
    out, total = [], sum(g["revenue"] for g in groups)
    for c in groups[0]["costs"]:
        overall = sum(g["costs"][c] for g in groups) / total if total > 0 else 0
        for g in groups:
            share = g["costs"][c] / g["revenue"] if g["revenue"] > 0 else 0
            if share >= max(BIG_COST, 2 * overall):
                out.append(
                    f"STANDS OUT: {c} takes {pct(share)} of revenue from {g['group']}, "
                    f"against {pct(overall)} overall."
                )
    return out


def table(rows, by, cac, revenue, cost, count=None, when=None, before=None) -> str:
    groups, notes = by_group(rows, by, cac, revenue, cost, count, when, before)
    losing = [g["group"] for g in groups if g["earned"] < 0]
    behind = [g["group"] for g in groups if g["earned"] >= 0 and g["net"] < 0]
    out = []
    if losing:
        out.append(f"LOSES MONEY BEFORE ACQUISITION COST: {', '.join(losing)}")
    if behind:
        out.append(f"NOT YET PAID BACK: {', '.join(behind)}")
    if not out:
        out.append("EVERY GROUP HAS PAID BACK so far." if by else "PAID BACK so far.")
    out.append("")
    head = [by or "group", "customers", "cost to win, each", "earned so far, each"]
    head += ["left, each", "earned per 1.00 spent", "left, total"]
    if when:
        head.append("average age, days")
    out += ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for g in groups:
        n = g["count"]
        cells = [g["group"], f"{n:,.0f}", money(g["cac"] / n), money(g["earned"] / n)]
        cells += [money(g["net"] / n), "no cost" if g["ratio"] is None else money(g["ratio"])]
        cells += [money(g["net"])] + ([f"{g['age_days']:.0f}"] if when else [])
        out.append("| " + " | ".join(cells) + " |")
    out.append("")
    if when:
        young = too_new(groups)
        if young:
            out.append(
                f"TOO NEW TO COMPARE: {', '.join(young)}. Their customers are much newer than "
                "average, so they've had less time to earn. Don't call them unprofitable yet: "
                f"run it again with --before {groups[0]['halfway']}."
            )
    else:
        out.append("No --when column, so this can't tell whether some groups are just newer.")
    out += heavy_costs(groups)
    if before:
        out.append(f"Only customers who signed up before {before}.")
    out.append("'Earned so far, each' is also the most you could have paid to win one.")
    out += [
        f"Earned = {' + '.join(revenue)}{''.join(' - ' + c for c in cost)}.",
        "This is what has happened so far, not a forecast.",
        *notes,
    ]
    return "\n".join(out)


def columns(rows: list[dict]) -> str:
    """Column names and types only: rows may hold personal data."""
    out = [f"{len(rows):,} rows. Columns:"]
    for c in rows[0] if rows else []:
        cells = [x for x in ((r[c] or "").strip() for r in rows) if x]
        try:
            for x in cells:
                number(x, c, 0)
            kind = "numbers"
        except ValueError:
            kind = "text or dates"
        out.append(
            f"- {c}: {kind}, {len(set(cells)):,} different, {len(rows) - len(cells):,} blank"
        )
    out.append("Next: --by <group> --cac <column> --revenue <column> --cost <column>")
    return "\n".join(out)


# --- Command line -------------------------------------------------------------------------------


def lines(flag: str, given: list[str]) -> dict[str, float]:
    out: dict[str, float] = {}
    for i, text in enumerate(given):
        name, _, value = text.rpartition("=")
        name = name.strip() or (flag if len(given) == 1 else f"{flag} {i + 1}")
        try:
            amount = float(re.sub(r"[£$€,]", "", value))
        except ValueError:
            amount = math.nan
        if not math.isfinite(amount):
            raise ValueError(f"--{flag} needs a number, e.g. --{flag} {name}=4.50")
        if name in out:
            raise ValueError(f"--{flag} {name} is given twice.")
        out[name] = amount
    return out


def run(a) -> str:
    if a.file:
        try:
            with open(a.file, newline="", encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
        except (OSError, UnicodeDecodeError) as e:
            raise ValueError(f"Can't read that file ({type(e).__name__}).") from None
        if any(None in r or None in r.values() for r in rows):
            raise ValueError("Some rows have more or fewer cells than the header.")
        if not (a.cac or a.revenue or a.cost):
            return columns(rows)
        if not (a.cac and a.revenue):
            raise ValueError("Name at least one --cac column and one --revenue column.")
        return table(rows, a.by, a.cac, a.revenue, a.cost, a.count, a.when, a.before)
    churn = a.churn
    if a.yearly_churn is not None:
        if churn is not None:
            raise ValueError("Give --churn or --yearly-churn, not both.")
        if not 0 <= a.yearly_churn <= 1:
            raise ValueError("--yearly-churn is a share between 0 and 1, e.g. 0.3.")
        churn = 1 - (1 - a.yearly_churn) ** (1 / 12)
    missing = []
    if not a.cac:
        missing.append("- cac: what it costs to win one customer or signup")
    if not a.revenue:
        missing.append("- revenue: what one active customer brings in per month, line by line")
    if not a.cost:
        missing.append("- cost: what serving one active customer costs per month (0 if truly none)")
    if churn is None:
        missing.append("- churn: the share of active customers lost each month or year")
    if missing:
        return "NO VERDICT YET. Still needed:\n" + "\n".join(missing)
    figures = [lines(k, getattr(a, k)) for k in ("cac", "revenue", "cost")]
    return report(
        *figures,
        churn,
        1.0 if a.activation is None else a.activation,
        a.months,
        a.yearly_churn is not None,
    )


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("file", nargs="?")
    for flag in ("cac", "revenue", "cost"):
        ap.add_argument(f"--{flag}", action="append", default=[])
    for flag in ("churn", "yearly-churn", "activation"):
        ap.add_argument(f"--{flag}", type=float)
    ap.add_argument("--months", type=int, default=36)
    for flag in ("by", "count", "when", "before"):
        ap.add_argument(f"--{flag}")
    try:
        print(run(ap.parse_args()))
    except ValueError as e:
        sys.exit(f"Can't work this out: {e}")


if __name__ == "__main__":
    main()
