#!/usr/bin/env python3
"""Find what moved a conversion rate, straight from a CSV export. Stdlib only, runs locally.

    python diagnose_csv.py data.csv                                      # list the columns
    python diagnose_csv.py data.csv --when signup_date --hit activated   # diagnose

One row per customer: --hit is 1/0, yes/no, true/false, or a date that's blank if it never
happened. Summary table: --hit is the count converted and --n is the count they came from.

It drops recent periods that look unfinished, finds when the rate moved, compares equal periods
either side, splits the change into mix and rate, and names the segments that moved most. It
prints column names, segment names and totals, never individual rows.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections import defaultdict
from datetime import date, timedelta
from itertools import combinations
from statistics import median

from mix_rate import decompose

YES, NO = {"1", "true", "yes", "y", "1.0"}, {"0", "false", "no", "n", "0.0"}
MAX_VALUES, MIN_N = 30, 30


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def pts(x: float) -> str:
    return f"{round(100 * x, 1) + 0.0:+.1f} points"


def read(path: str) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]
    if not rows:
        raise ValueError("The file has no rows.")
    return rows


def list_columns(rows) -> str:
    out = [f"{len(rows):,} rows. Columns:"]
    for c in rows[0]:
        vals = {r[c] for r in rows}
        few = len(vals) <= MAX_VALUES and len(vals) * 5 <= len(rows)
        shown = ", ".join(sorted(v or "(blank)" for v in vals)) if few else "values not shown"
        out.append(f"- {c}: {len(vals):,} different ({shown})")
    return "\n".join(out)


def period(value: str, by: str) -> str | int:
    """Dates become the Monday of their week, or their month. Anything else is used as it is."""
    try:
        d = date.fromisoformat(value[:10])
    except ValueError:
        return int(value) if value.lstrip("-").isdigit() else value
    return value[:7] if by == "month" else (d - timedelta(days=d.weekday())).isoformat()


def outcomes(rows, hit: str, n: str | None):
    """Yield (row, n, hits). Also returns how many rows had no usable outcome."""
    if n:
        used = [(r, float(r[n]), float(r[hit])) for r in rows if r[n] and r[hit]]
        if any(h > m or h < 0 for _, m, h in used):
            raise ValueError(f"{hit} is larger than {n}, or negative, in some rows.")
        return used, len(rows) - len(used)
    vals = {r[hit].lower() for r in rows} - {""}
    if vals <= YES | NO:
        used = [(r, 1, r[hit].lower() in YES) for r in rows if r[hit]]
        return used, len(rows) - len(used)
    try:
        [date.fromisoformat(v[:10]) for v in vals]
    except ValueError:
        raise ValueError(f"{hit} must be 1/0, yes/no, or a date. For counts, add --n.") from None
    return [(r, 1, bool(r[hit])) for r in rows], 0


def tally(data, key) -> dict:
    t = defaultdict(lambda: [0, 0])
    for r, n, h in data:
        k = key(r)
        t[k][0] += n
        t[k][1] += h
    return {k: (n, h / n) for k, (n, h) in t.items() if n}


def z_score(a: tuple[float, float], b: tuple[float, float]) -> float:
    p = (a[0] * a[1] + b[0] * b[1]) / (a[0] + b[0])
    se = math.sqrt(p * (1 - p) * (1 / a[0] + 1 / b[0]))
    return (b[1] - a[1]) / se if se else 0.0


def pool(series: dict, keys) -> tuple[float, float]:
    n = sum(series[k][0] for k in keys)
    return n, sum(series[k][0] * series[k][1] for k in keys) / n


def unfinished(series: dict, order: list) -> list:
    """The last one to three periods, if each is well below what came before and still falling."""
    for k in (3, 2, 1):
        if len(order) < k + 6:
            continue
        tail, usual = order[-k:], median(series[p][1] for p in order[-k - 4 : -k])
        rates = [series[p][1] for p in tail]
        clear = z_score(pool(series, order[-k - 4 : -k]), pool(series, tail)) < -4
        falling = rates == sorted(rates, reverse=True)
        if clear and falling and all(r < 0.8 * usual for r in rates):
            return tail
    return []


def find_split(series: dict, order: list) -> int:
    edge = 2 if len(order) >= 4 else 1
    splits = range(edge, len(order) - edge + 1)
    return max(splits, key=lambda i: abs(z_score(pool(series, order[:i]), pool(series, order[i:]))))


def moved(before: dict, after: dict) -> dict:
    """z-score of each segment's own rate change, for segments big enough to judge."""
    both = [k for k in before if k in after and min(before[k][0], after[k][0]) >= MIN_N]
    return {k: z_score(before[k], after[k]) for k in both}


def diagnose(rows, when, hit, n=None, dims=None, by="week", split=None, keep_recent=False) -> str:
    for c in [when, hit, *([n] if n else []), *(dims or [])]:
        if c not in rows[0]:
            raise ValueError(f"No column {c!r}. Columns: {', '.join(rows[0])}.")
    data, skipped = outcomes([r for r in rows if r[when]], hit, n)
    for r, _, _ in data:
        r["\0p"] = period(r[when], by)
    if len({type(r["\0p"]) for r, _, _ in data}) > 1:
        raise ValueError(f"{when} mixes dates, numbers or text. Clean it first.")
    series = tally(data, lambda r: r["\0p"])
    order = sorted(series)
    recent = [] if keep_recent else unfinished(series, order)
    order = order[: len(order) - len(recent)]
    if len(order) < 2:
        raise ValueError(f"{when} needs at least two periods.")
    if split is None:
        i = find_split(series, order)
    else:
        i = next((j for j, p in enumerate(order) if str(p) >= str(period(split, by))), 0)
        if isinstance(order[0], int):
            i = next((j for j, p in enumerate(order) if p >= int(split)), 0)
        if i == 0:
            raise ValueError(f"--split must fall between {order[1]} and {order[-1]}.")
    width = min(i, len(order) - i) if split is None else len(order) - i
    old, new = order[max(0, i - width) : i], order[i:]
    a, b = pool(series, old), pool(series, new)
    change = b[1] - a[1]
    half = 1.96 * math.sqrt(a[1] * (1 - a[1]) / a[0] + b[1] * (1 - b[1]) / b[0])
    # Picking the clearest of many possible breaks finds one in pure noise, so ask for more.
    noise = abs(z_score(a, b)) < (1.96 if split is not None else 3.0)

    flags = []
    if dims is None:
        skip = {when, hit, n, "\0p"}
        cols = [c for c in rows[0] if c not in skip]
        seen = {c: len({r[c] for r, _, _ in data}) for c in cols}
        limit = len(data) if n else len(data) / 5
        # Yes/no columns are often later steps of the same funnel, not kinds of customer.
        flags = [c for c in cols if {r[c].lower() for r, _, _ in data} <= YES | NO | {""}]
        dims = [c for c in cols if 2 <= seen[c] <= min(MAX_VALUES, limit) and c not in flags]
    before = [d for d in data if d[0]["\0p"] in set(old)]
    after = [d for d in data if d[0]["\0p"] in set(new)]
    parts = {}
    for c in dims:
        t0, t1 = (tally(x, lambda r, c=c: r[c] or "(blank)") for x in (before, after))
        parts[c] = (decompose(t0, t1), t0, t1, moved(t0, t1))
    cells = [(abs(z), c, k, *t) for c, (_, *t, zs) in parts.items() for k, z in zs.items()]
    for c, d in combinations(dims, 2):
        t0, t1 = (
            tally(x, lambda r, c=c, d=d: (r[c] or "(blank)", r[d] or "(blank)"))
            for x in (before, after)
        )
        for (u, v), z in moved(t0, t1).items():
            # Only worth naming a combination if it moved more clearly than either half alone.
            if abs(z) > max(abs(parts[c][3].get(u, 0)), abs(parts[d][3].get(v, 0))) * 1.1:
                cells.append((abs(z), f"{c} + {d}", (u, v), t0, t1))
    # Stricter than 1.96 because many segments are compared at once.
    bar = 3.0
    cells = sorted((c for c in cells if c[0] >= bar), key=lambda c: -c[0])
    cells = list({(t0[k], t1[k]): (z, c, k, t0, t1) for z, c, k, t0, t1 in cells[::-1]}.values())
    cells.sort(key=lambda c: -c[0])

    share = {c: p[0]["mix_effect"] / change for c, p in parts.items()} if change else {}
    top = max(share, key=share.get) if share else None
    if noise:
        verdict = "NO CLEAR CHANGE. The difference is within what chance alone would give."
    elif top and share[top] >= 0.6:
        verdict = f"MIX SHIFT by {top}. More of one kind of customer, not worse conversion."
    elif top and share[top] >= 0.3:
        verdict = f"BOTH. Part mix shift by {top}, part a real change in conversion."
    else:
        verdict = "RATE CHANGE. Conversion itself moved; customer mix explains little of it."
        for _, _, k, t0, t1 in cells:
            part = t0[k][0] / a[0] * (t1[k][1] - t0[k][1])
            if part / change >= 0.5:
                name = " + ".join(k) if isinstance(k, tuple) else k
                verdict += f" {name} alone accounts for {pts(part)} of the {pts(change)}."
                break
    if top and not noise and share[top] >= 0.3:
        # Other columns move only because the mix did; look inside the column that shifted.
        cells = [c for c in cells if top in c[1].split(" + ")]

    how = "chosen by --split" if split is not None else "found as the clearest break"
    out = [
        f"VERDICT: {verdict}",
        "",
        f"Before: {old[0]} to {old[-1]}: {pct(a[1])} of {a[0]:,.0f}",
        f"After:  {new[0]} to {new[-1]}: {pct(b[1])} of {b[0]:,.0f}  (start {how})",
        f"Change: {pts(change)} (95% range {pts(change - half)} to {pts(change + half)})",
        f"Volume: {b[0] / a[0]:.1f}x. Converted: {a[0] * a[1]:,.0f} to {b[0] * b[1]:,.0f}",
    ]
    if recent:
        rates = ", ".join(f"{p} {pct(series[p][1])}" for p in recent)
        out.append(
            f"Left out as probably unfinished: {rates}. Customers there may not have had time to "
            "convert. If they have, rerun with --keep-recent: this would be a real, sharp drop."
        )
    if flags:
        out.append(f"Yes/no columns not used to split: {', '.join(flags)}. Add with --dims.")
    if skipped:
        out.append(f"Skipped {skipped:,} rows with no outcome.")
    if parts:
        out += ["", "How much of the change is mix, and how much is rate, by column:"]
        for c in sorted(parts, key=lambda c: -share.get(c, 0)):
            d = parts[c][0]
            out.append(
                f"- {c}: mix {pts(d['mix_effect'])}, rate {pts(d['rate_effect'])}, "
                f"both {pts(d['interaction_effect'])}"
            )
    if top and not noise and share[top] >= 0.3:
        d, t0, t1, _ = parts[top]
        out += ["", f"What changed in the mix ({top}):"]
        for s in sorted(d["segments"], key=lambda s: -abs(s["share"] - s["baseline_share"]))[:4]:
            k = s["segment"]
            n0, n1 = t0.get(k, (0, 0))[0], t1.get(k, (0, 0))[0]
            times = f"{n1 / n0:.1f}x" if n0 else "new"
            out.append(
                f"- {k}: {n0:,.0f} to {n1:,.0f} ({times}), share {pct(s['baseline_share'])} to "
                f"{pct(s['share'])}, converts {pct(s['baseline_rate'])} to {pct(s['rate'])}"
            )
    held = f" (within {top}, the column that shifted)" if cells and top in cells[0][1] else ""
    held = held if verdict.startswith(("MIX", "BOTH")) else ""
    out += ["", f"Segments whose own conversion clearly moved{held}:"]
    for _, c, k, t0, t1 in cells[:5]:
        name = " + ".join(k) if isinstance(k, tuple) else k
        out.append(
            f"- {name} ({c}): {pct(t0[k][1])} of {t0[k][0]:,.0f} to {pct(t1[k][1])} of "
            f"{t1[k][0]:,.0f}, {pts(t1[k][1] - t0[k][1])}"
        )
    if not cells:
        out.append("- none")
    shown = [p for p in sorted(series) if p >= old[0]]
    out += ["", "Rate by period:", ", ".join(f"{p} {pct(series[p][1])}" for p in shown)]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csv")
    ap.add_argument("--when", help="date, week or month column")
    ap.add_argument("--hit", help="outcome column (or count converted, with --n)")
    ap.add_argument("--n", help="summary tables: count they came from")
    ap.add_argument("--dims", help="columns to split by, comma-separated (default: all that fit)")
    ap.add_argument("--by", choices=["week", "month"], default="week")
    ap.add_argument("--split", help="first period of 'after', if you know when it changed")
    ap.add_argument("--where", action="append", default=[], metavar="COLUMN=VALUE")
    ap.add_argument("--keep-recent", action="store_true")
    a = ap.parse_args()
    try:
        rows = read(a.csv)
        for w in a.where:
            col, _, val = w.partition("=")
            if col not in rows[0]:
                raise ValueError(f"No column {col!r}. Columns: {', '.join(rows[0])}.")
            rows = [r for r in rows if r[col] == val]
            if not rows:
                raise ValueError(f"No rows where {w}.")
        if not (a.when and a.hit):
            print(list_columns(rows))
            return
        dims = [d.strip() for d in a.dims.split(",")] if a.dims else None
        print(diagnose(rows, a.when, a.hit, a.n, dims, a.by, a.split, a.keep_recent))
    except (ValueError, OSError) as e:
        sys.exit(f"Can't diagnose this file: {e}")


if __name__ == "__main__":
    main()
