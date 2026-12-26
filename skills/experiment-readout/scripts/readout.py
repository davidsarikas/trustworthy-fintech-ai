#!/usr/bin/env python3
"""Read out an A/B test: is it valid, is it big enough, and did the new version win?

From figures (conversions/people assigned):
  python readout.py --control A=622/1410 --variant B=734/1337 --worth 0.03

From a CSV with one row per person (no other options: lists the columns):
  python readout.py test.csv
  python readout.py test.csv --group variant --control A --metric activated --worth 0.03 \\
      --guardrail had_dispute:lower --id customer_id

--worth is the smallest gain worth shipping: 0.03 or 3pp for a rate, or an amount for a number
such as revenue per person. Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from statistics import NormalDist

SRM_P = 0.001  # below this, the group sizes don't fit the planned split
POWER = 0.8
Z = NormalDist().inv_cdf(0.975)  # 95% intervals
Z_POWER = NormalDist().inv_cdf(POWER)
MIN_MEAN = 100  # people per group before the interval for an average can be trusted
MAX_VALUES = 30
YES, NO = {"1", "1.0", "true", "yes", "y"}, {"0", "0.0", "false", "no", "n", ""}


# --- Statistics ---------------------------------------------------------------------------------


def split_p(a: float, b: float, share_a: float = 0.5) -> float:
    """Chance of group sizes at least this uneven if the planned split was working."""
    n = a + b
    chi2 = (a - n * share_a) ** 2 / (n * share_a) + (b - n * (1 - share_a)) ** 2 / (
        n * (1 - share_a)
    )
    return math.erfc(math.sqrt(chi2 / 2))


def wilson(x: float, n: float) -> tuple[float, float]:
    p, z2 = x / n, Z * Z
    mid = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = Z / (1 + z2 / n) * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))
    return mid - half, mid + half


class Rate:
    """People who did something, out of everyone assigned."""

    unit = "pp"

    def __init__(self, x: float, n: float):
        if not 0 <= x <= n or n <= 0:
            raise ValueError("Conversions must be between 0 and the number of people assigned.")
        self.x, self.n, self.value = x, n, x / n
        self.low, self.high = wilson(x, n)
        self.var = self.value * (1 - self.value)


class Mean:
    """An amount per person, such as revenue."""

    unit = ""

    def __init__(self, values: list[float]):
        self.n = len(values)
        if self.n < MIN_MEAN:
            raise ValueError(f"An average needs at least {MIN_MEAN} people in each group.")
        self.value = math.fsum(values) / self.n
        self.var = math.fsum((v - self.value) ** 2 for v in values) / (self.n - 1)
        half = Z * math.sqrt(self.var / self.n)
        self.low, self.high = self.value - half, self.value + half


def difference(a, b) -> tuple[float, float, float]:
    """b - a with its 95% interval (Newcombe's method: exact enough for small rates too)."""
    d = b.value - a.value
    return (
        d,
        d - math.hypot(b.value - b.low, a.high - a.value),
        d + math.hypot(b.high - b.value, a.value - a.low),
    )


def power(a, b, gain: float) -> tuple[float, int]:
    """(chance of detecting a true gain this big, people needed in total for an 80% chance).

    Uses the control group's rate, not the observed lift, so a lucky result can't raise it.
    """
    var_b = a.var
    if isinstance(a, Rate):
        p = min(max(a.value + gain, 0), 1)
        var_b = p * (1 - p)
    se = math.sqrt(a.var / a.n + var_b / b.n)
    if se == 0:
        raise ValueError("Everyone in the control group has the same result, so there's no test.")
    size = abs(gain)
    needed = (a.n + b.n) * ((Z + Z_POWER) * se / size) ** 2
    return NormalDist().cdf(size / se - Z), math.ceil(needed)


# --- The readout --------------------------------------------------------------------------------


def fmt(x: float, unit: str, sign: bool = True) -> str:
    text = f"{100 * x:+.1f}pp" if unit == "pp" else f"{x:+,.2f}"
    return text if sign else text.lstrip("+-")


def level(m) -> str:
    return f"{100 * m.value:.1f}%" if m.unit == "pp" else f"{m.value:,.2f}"


def readout(
    names, metric, a, b, worth, lower, guardrails, share_a, sizes, planned, notes=()
) -> str:
    """guardrails: [(name, a, b, lower_is_better)]. sizes: people assigned to each group."""
    control, variant = names
    n = sum(sizes)
    p = split_p(*sizes, share_a)
    plan = f"{100 * share_a:g}/{100 * (1 - share_a):g}"
    counts = f"{control} has {sizes[0]:,.0f} people and {variant} has {sizes[1]:,.0f}"
    chance = "less than 1 in 1,000,000" if p < 1e-6 else f"about 1 in {1 / p:,.0f}"
    if p < SRM_P:
        return "\n".join([
            "VERDICT: INVALID TEST. Don't ship on it, and don't quote its result.",
            f"The groups are the wrong size: {counts}, for a planned {plan} split. The chance of "
            f"that happening by luck is {chance}.",
            "That usually means people are missing from one group, so the two aren't comparable. "
            "The difference in results is left out on purpose: it can't be trusted, whichever way "
            "it points.",
            "Next: find where people go missing (--by with a column such as platform, country, "
            "date or an earlier step), fix it, and run the test again with new people.",
            *notes,
        ])  # fmt: skip
    ok = f"Group sizes: OK. {counts}, for a planned {plan} split."
    if worth is None:
        return "\n".join([
            "NO VERDICT YET. Still needed:",
            "- worth: the smallest gain that would make this worth shipping. Decide it without "
            "looking at the result.",
            ok,
            *notes,
        ])  # fmt: skip
    way = -1 if lower else 1
    d, lo, hi = difference(a, b)
    gain_lo, gain_hi = sorted((way * lo, way * hi))
    pw, needed = power(a, b, way * worth)
    unit = a.unit
    interval = f"{fmt(lo, unit)} and {fmt(hi, unit)}"
    bar = fmt(worth, unit, sign=False)
    harmed, guards = [], []
    for name, ga, gb, low_good in guardrails:
        gd, glo, ghi = difference(ga, gb)
        worse, best = (ghi, glo) if low_good else (glo, ghi)
        is_harm = best > 0 if low_good else best < 0
        harmed += [name] if is_harm else []
        could = worse > 0 if low_good else worse < 0
        state = "GOT WORSE" if is_harm else "no clear harm"
        tail = f"; could be as bad as {fmt(worse, ga.unit)}" if could else "; harm ruled out"
        guards.append(
            f"- {name} ({'lower' if low_good else 'higher'} is better): {level(ga)} to "
            f"{level(gb)}, {fmt(gd, ga.unit)}: {state}{tail}"
        )
    early = planned and n < 0.95 * planned
    big_enough = pw >= POWER
    if gain_hi < 0:
        verdict = f"{variant} LOSES on {metric}."
    elif early:
        verdict = (
            f"NO WINNER: STOPPED EARLY, at {n:,.0f} of {planned:,} planned people. Stopping when a "
            "result looks good makes false wins much more likely."
        )
    elif gain_lo >= worth:
        verdict = f"{variant} WINS on {metric}, by at least the {bar} that's worth shipping."
    elif gain_hi < worth:
        verdict = f"NOT WORTH SHIPPING: the test rules out a gain as big as {bar} on {metric}."
    elif not big_enough:
        verdict = f"NO WINNER: THE TEST IS TOO SMALL to call a gain of {bar} on {metric}."
        if gain_lo > 0:
            verdict += (
                " The result is statistically significant, but small tests that come out "
                "significant usually overstate the gain."
            )
    elif gain_lo > 0:
        verdict = f"{variant} WINS on {metric}, but the gain may be smaller than {bar}."
    else:
        verdict = f"NO WINNER: {variant} may be no better than {control} on {metric}."
    if harmed and "WINS" in verdict:
        verdict += f" BUT {', '.join(harmed)} GOT WORSE, so it isn't a clean win."
    out = [f"VERDICT: {verdict}", "", ok]
    out.append(f"{metric}: {control} {level(a)}, {variant} {level(b)}.")
    out.append(
        f"Difference: {fmt(d, unit)}"
        + (f" ({100 * d / a.value:+.0f}% relative)" if a.value > 0 else "")
        + f". The true difference is probably between {interval} (95% interval)."
    )
    out.append(
        f"Size: this test had a {100 * pw:.0f}% chance of detecting a true gain of {bar}. "
        + (
            "80% or more is enough."
            if big_enough
            else f"For 80% it needs about {needed:,} people in total, and it had {n:,.0f}."
        )
    )
    if not big_enough and gain_lo >= worth:
        out.append(f"That doesn't matter here, because the whole interval is above {bar}.")
    if not big_enough and gain_lo < worth <= gain_hi:
        out.append(
            "To find out, run a new test planned at that size. Don't top this one up: adding "
            "people after seeing the result makes false wins more likely."
        )
    out.append("Guardrails:" if guards else "Guardrails: none given.")
    out += guards
    return "\n".join([*out, *notes])


# --- From a CSV ---------------------------------------------------------------------------------


def measure(cells: dict[str, list[str]], col: str, names) -> tuple:
    """Both groups as rates if the column is yes/no, otherwise as averages."""
    text = {g: [(c or "").strip().lower() for c in cells[g]] for g in names}
    if all(c in YES | NO for g in names for c in text[g]):
        return tuple(Rate(sum(c in YES for c in text[g]), len(text[g])) for g in names)
    out = []
    for g in names:
        try:
            values = [float(re.sub(r"[£$€,\s]", "", c) or 0) for c in text[g]]
        except ValueError:
            values = [math.nan]
        if not all(map(math.isfinite, values)):
            raise ValueError(f"'{col}' must be yes/no, 1/0 or a number for every person.")
        out.append(Mean(values))
    return tuple(out)


def load(path: str) -> list[dict]:
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    except (OSError, UnicodeDecodeError) as e:
        raise ValueError(f"Can't read that file ({type(e).__name__}).") from None
    if not rows:
        raise ValueError("The file has no rows.")
    if any(None in r or None in r.values() for r in rows):
        raise ValueError("Some rows have more or fewer cells than the header.")
    return rows


def columns(rows: list[dict]) -> str:
    """Names and shapes only: rows may hold personal data."""
    out = [f"{len(rows):,} rows. Columns:"]
    for c in rows[0]:
        cells = [r[c].strip().lower() for r in rows]
        blank = sum(not x for x in cells)
        values = {r[c].strip() for r in rows} - {""}
        kind = f"{len(values):,} different"
        if set(cells) <= YES | NO:
            kind = "yes/no"
        elif len(values) <= 5 and all(cells.count(v.lower()) >= 20 for v in values):
            kind = f"groups {', '.join(sorted(values))}"  # too common to identify anyone
        out.append(f"- {c}: {kind}, {blank:,} blank")
    out.append(
        "Next: --group <column> --control <its old version> --metric <column> --worth <gain>"
    )
    return "\n".join(out)


def by_group(rows, group, control, id_col=None) -> tuple[tuple[str, str], dict, list[str]]:
    """Rows per group (control first), after dropping people who can't be counted."""
    notes = []
    blank = sum(not r[group].strip() for r in rows)
    if blank:
        notes.append(f"NOTE: {blank:,} people have no group and were left out. Ask why.")
    rows = [r for r in rows if r[group].strip()]
    names = sorted({r[group].strip() for r in rows})
    if len(names) != 2:
        shown = ", ".join(names[:5]) if len(names) <= MAX_VALUES else "too many to list"
        raise ValueError(f"'{group}' must hold exactly 2 groups. It has {len(names)}: {shown}.")
    if control not in names:
        raise ValueError(f"--control must be one of: {', '.join(names)}.")
    if id_col:
        seen: dict[str, list[str]] = {}
        for r in rows:
            seen.setdefault(r[id_col].strip(), []).append(r[group].strip())
        both = {i for i, g in seen.items() if len(set(g)) > 1}
        if any(len(g) > 1 for i, g in seen.items() if i not in both):
            raise ValueError(f"Some values of '{id_col}' repeat. It needs one row per person.")
        if both:
            notes.append(f"NOTE: {len(both):,} people were in both groups and were left out.")
        rows = [r for r in rows if r[id_col].strip() not in both]
    names.remove(control)
    names = (control, names[0])
    groups = {g: [r for r in rows if r[group].strip() == g] for g in names}
    if not all(groups.values()):
        raise ValueError("One of the groups is empty.")
    return names, groups, notes


def where(names, groups, col, share_a) -> str:
    """Group sizes for each value of a column, most uneven first. Never results."""
    sizes: dict[str, list[int]] = {}
    for i, g in enumerate(names):
        for r in groups[g]:
            sizes.setdefault(r[col].strip() or "(blank)", [0, 0])[i] += 1
    if len(sizes) > MAX_VALUES:
        raise ValueError(f"'{col}' has {len(sizes)} different values. Pick one with fewer.")
    rows = sorted((split_p(*s, share_a), v, s) for v, s in sizes.items())
    out = ["", f"Group sizes by {col}, most uneven first:"]
    out += [f"| {col} | {names[0]} | {names[1]} | fits the split? |", "| --- | --- | --- | --- |"]
    out += [f"| {v} | {a:,} | {b:,} | {'NO' if p < SRM_P else 'yes'} |" for p, v, (a, b) in rows]
    return "\n".join(out)


# --- Command line -------------------------------------------------------------------------------


def parse_worth(text: str | None) -> float | None:
    if text is None:
        return None
    m = re.fullmatch(r"\s*[£$€]?\s*(\d*\.?\d+)\s*(pp)?\s*", text.replace(",", ""))
    x = float(m[1]) / (100 if m[2] else 1) if m else 0
    if x <= 0:
        raise ValueError("--worth needs a gain like 0.03 or 3pp (3 points), or an amount.")
    return x


def parse_split(text: str) -> float:
    m = re.fullmatch(r"\s*(\d+\.?\d*)\s*/\s*(\d+\.?\d*)\s*", text)
    if not m or not float(m[1]) or not float(m[2]):
        raise ValueError("--split needs two numbers, control first, e.g. 50/50 or 90/10.")
    return float(m[1]) / (float(m[1]) + float(m[2]))


def parse_count(text: str) -> tuple[float, float]:
    m = re.fullmatch(r"\s*([\d,]+)\s*/\s*([\d,]+)\s*", text)
    if not m:
        raise ValueError("Results look like 62/400: conversions, then people assigned.")
    return tuple(float(x.replace(",", "")) for x in m.groups())


def parse_guardrail(text: str) -> tuple[str, bool, str]:
    m = re.fullmatch(r"([^:=]+):(lower|higher)(?:=(.+))?", text.strip())
    if not m:
        raise ValueError("--guardrail needs a direction: name:lower or name:higher is better.")
    return m[1].strip(), m[2] == "lower", m[3] or ""


def run(a) -> str:
    share, worth = parse_split(a.split), parse_worth(a.worth)
    guards = [parse_guardrail(g) for g in a.guardrail]
    if a.file:
        rows = load(a.file)
        if not a.group:
            return columns(rows)
        used = [a.group, a.metric, a.id, *a.by, *(g[0] for g in guards)]
        for c in filter(None, used):
            if c not in rows[0]:
                raise ValueError(f"No column '{c}'. Columns: {', '.join(rows[0])}")
        if not a.control or not a.metric:
            raise ValueError("Name the --control group and the --metric column.")
        names, groups, notes = by_group(rows, a.group, a.control, a.id)
        cells = lambda c: {g: [r[c] for r in groups[g]] for g in names}  # noqa: E731
        first = measure(cells(a.metric), a.metric, names)
        guardrails = [(c, *measure(cells(c), c, names), low) for c, low, _ in guards]
        sizes, metric = tuple(len(groups[g]) for g in names), a.metric
        notes += [where(names, groups, c, share) for c in a.by]
    else:
        if not (a.control and a.variant):
            raise ValueError("Give a CSV, or --control A=40/400 and --variant B=62/400.")
        if a.by or a.id or a.group:
            raise ValueError("--group, --id and --by need a CSV.")
        pairs = [t.rpartition("=")[::2] for t in (a.control, a.variant)]
        names = tuple(n.strip() or d for (n, _), d in zip(pairs, "AB", strict=True))
        first = tuple(Rate(*parse_count(c)) for _, c in pairs)
        guardrails, notes = [], []
        for name, low, counts in guards:
            both = counts.split(",")
            if len(both) != 2:
                raise ValueError(
                    f"--guardrail {name} needs both groups, e.g. {name}:lower=9/400,12/400"
                )
            guardrails.append((name, *(Rate(*parse_count(c)) for c in both), low))
        sizes, metric = (first[0].n, first[1].n), a.metric or "conversion"
    if worth is not None and isinstance(first[0], Rate) and worth >= 1:
        raise ValueError(f"--worth {a.worth} means {100 * worth:g} points. For 3 points, use 3pp.")
    return readout(
        names, metric, *first, worth, a.lower_is_better, guardrails, share, sizes, a.planned, notes
    )


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("file", nargs="?")
    for flag in ("control", "variant", "group", "metric", "worth", "id"):
        ap.add_argument(f"--{flag}")
    ap.add_argument("--guardrail", action="append", default=[], metavar="NAME:lower|higher")
    ap.add_argument("--by", action="append", default=[], help="show group sizes for each value")
    ap.add_argument("--split", default="50/50", help="planned split, control first")
    ap.add_argument("--planned", type=int, help="people planned in total, if set beforehand")
    ap.add_argument("--lower-is-better", action="store_true")
    try:
        print(run(ap.parse_args()))
    except ValueError as e:
        sys.exit(f"Can't read this out: {e}")


if __name__ == "__main__":
    main()
