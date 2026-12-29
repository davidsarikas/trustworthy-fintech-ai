#!/usr/bin/env python3
"""How many test cases an AI feature needs, and whether the cases you have would catch a failure.

  python eval_plan.py --risk wrong_fee=99% --risk rude_reply=95%
  python eval_plan.py --risk wrong_fee=99% --risk rude_reply=95% cases.jsonl
  python eval_plan.py --risk wrong_fee=99% --seen 38/40        (what a result you have shows)

A pass mark is the share of replies that must be right. The sizes are what it takes to show that
mark with 95% confidence. Each line of cases.jsonl is one case:

  {"id": "...", "risk": "wrong_fee", "question": "...",
   "checks": [{"type": "contains", "values": ["£3"]}], "right_answers": ["...", "..."],
   "wrong_answer": "..."}

or, when only a person can tell: "checks": [], "ask_a_person": "a yes/no question; yes is a pass".
Exit code 1 if a case needs fixing. Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shlex
import sys

CHANCE = 0.05  # how often a feature that misses its mark may still pass
FIELDS = {"contains": "values", "not_contains": "values", "regex": "pattern", "citation": "pack"}
TYPES = {*FIELDS, "grounding"}
TODO = "TODO"
QUOTES = str.maketrans("\u2018\u2019\u201c\u201d", "''\"\"")


# --- How many cases -----------------------------------------------------------------------------


def luck(n: int, misses: int, mark: float) -> float:
    """Chance that a feature only just as good as its mark makes this few misses in n cases."""
    logs = (
        math.lgamma(n + 1)
        - math.lgamma(k + 1)
        - math.lgamma(n - k + 1)
        + k * math.log(1 - mark)
        + (n - k) * math.log(mark)
        for k in range(misses + 1)
    )
    return math.fsum(map(math.exp, logs))


def needed(mark: float, misses: int = 0) -> int:
    """Fewest cases that show the mark, if at most this many go wrong."""
    low, high = misses, misses + 1
    while luck(high, misses, mark) > CHANCE:
        low, high = high, high * 2
    while high - low > 1:
        mid = (low + high) // 2
        low, high = (mid, high) if luck(mid, misses, mark) > CHANCE else (low, mid)
    return high


def allowed(n: int, mark: float) -> int:
    """Most misses n cases can have and still show the mark. -1 if there are too few cases."""
    k = -1
    while k + 1 < n and luck(n, k + 1, mark) <= CHANCE:
        k += 1
    return k


def shown(n: int, misses: int) -> float:
    """The highest mark this result shows, rounded down to 0.1%."""
    low, high = 0.0, 1.0
    for _ in range(50):
        mid = (low + high) / 2
        low, high = (mid, high) if 0 < mid and luck(n, misses, mid) <= CHANCE else (low, mid)
    return math.floor(1000 * low) / 1000


def parse_seen(text: str) -> tuple[int, int]:
    m = re.fullmatch(r"\s*(\d+)\s*/\s*(\d+)\s*", text)
    if not m or not 0 < int(m[1]) <= int(m[2]) <= 1_000_000:
        raise ValueError(f"--seen {text}: write it as right/total, like 38/40.")
    return int(m[1]), int(m[2])


def parse_risk(text: str) -> tuple[str, float]:
    m = re.fullmatch(r"([a-z][a-z0-9_]*)=(\d+\.?\d*)%", text.strip())
    if not m:
        raise ValueError(f"--risk {text}: write it like wrong_fee=99%, in lower case.")
    name, mark = m[1], float(m[2]) / 100
    if name in TYPES:
        raise ValueError(f"--risk {name}: that's the name of a check. Pick another name.")
    if mark >= 1:
        raise ValueError(
            f"--risk {name}: no number of cases can show 100%. Pick a mark such as 99% or 99.9%, "
            "and stop the launch on any miss if one is too many."
        )
    if not 0.5 <= mark <= 0.9999:
        raise ValueError(f"--risk {name}: the pass mark must be from 50% to 99.99%.")
    return name, mark


# --- The cases ----------------------------------------------------------------------------------


def text_check(c: dict, answer: str) -> bool:
    """The checks that need only the reply. Same rules as evals/harness.py; a test compares them."""
    answer = answer.translate(QUOTES)
    if c["type"] == "regex":
        return re.search(c["pattern"], answer, re.IGNORECASE) is not None
    found = [v.translate(QUOTES).lower() in answer.lower() for v in c["values"]]
    return all(found) if c["type"] == "contains" else not any(found)


def is_text(x) -> bool:
    return isinstance(x, str) and bool(x.strip())


def check_fault(c) -> str:
    """What's wrong with one check, or ''."""
    kind = c.get("type") if isinstance(c, dict) else None
    if kind not in TYPES:
        return f"unknown check {kind!r}. Use {', '.join(sorted(TYPES))}"
    field = FIELDS.get(kind)
    value = c.get(field)
    if field == "values" and not (isinstance(value, list) and value and all(map(is_text, value))):
        return f"{kind} needs a list of texts in 'values'"
    if field in ("pattern", "pack") and not is_text(value):
        return f"{kind} needs '{field}'"
    if kind == "regex":
        try:
            re.compile(value)
        except re.error as e:
            return f"the pattern doesn't work: {e}"
    least = c.get("min", 0)
    if kind == "citation" and (not isinstance(least, int) or least < 0):
        return "citation 'min' must be a whole number"
    return ""


def case_faults(case: dict) -> list[str]:
    """What stops this case from telling a good reply from a bad one."""
    checks, question = case.get("checks"), case.get("ask_a_person")
    if not isinstance(checks, list):
        return ["needs 'checks' (a list)"]
    if bool(checks) == is_text(question):
        return ["needs either checks or 'ask_a_person', and not both"]
    if not checks:
        return []
    faults = [f for f in map(check_fault, checks) if f]
    if faults or TODO in json.dumps(checks):
        return faults
    texts = [c for c in checks if c["type"] in ("contains", "not_contains", "regex")]
    cites = any(c["type"] == "citation" and c.get("min", 0) for c in checks)
    if not cites and all(text_check(c, "") for c in texts):
        faults.append("a blank reply would pass. Add a check for what the reply must say")
    rights, wrong = case.get("right_answers"), case.get("wrong_answer")
    if not isinstance(rights, list) or not all(map(is_text, rights)) or len(set(rights)) < 2:
        return [*faults, "needs 'right_answers', at least two worded differently"]
    if not is_text(wrong):
        return [*faults, "needs a 'wrong_answer' to try the checks on"]
    for right in rights:
        if failed := [c for c in texts if not text_check(c, right)]:
            check = json.dumps(failed[0], ensure_ascii=False)
            faults.append(f"the right answer {right!r} fails {check}")
    if len(texts) == len(checks) and all(text_check(c, wrong) for c in texts):
        faults.append("its wrong_answer passes every check")
    return faults


def load(path: str) -> list[tuple[int, dict]]:
    try:
        with open(path, encoding="utf-8") as f:
            lines = [(i, line) for i, line in enumerate(f, 1) if line.strip()]
    except (OSError, UnicodeDecodeError) as e:
        raise ValueError(f"Can't read that file ({type(e).__name__}).") from None
    cases = []
    for i, line in lines:
        try:
            case = json.loads(line)
        except json.JSONDecodeError as e:
            raise ValueError(f"Line {i} isn't valid JSON: {e.msg}.") from None
        if not isinstance(case, dict):
            raise ValueError(f"Line {i} must be one case in curly brackets.")
        cases.append((i, case))
    if not cases:
        raise ValueError("The file has no cases.")
    return cases


def review(cases: list[tuple[int, dict]], risks: dict[str, float]) -> list[str]:
    faults, ids, asked = [], set(), set()
    by_person: dict[str, set[bool]] = {}
    for i, case in cases:
        name = case["id"] if is_text(case.get("id")) else f"line {i}"
        found = [f"needs '{k}'" for k in ("id", "question") if not is_text(case.get(k))]
        risk, key = case.get("risk"), (str(case.get("risk")), str(case.get("question")).lower())
        if not isinstance(risk, str) or risk not in risks:
            found.append(f"its risk is {risk!r}, which has no --risk pass mark")
        else:
            by_person.setdefault(risk, set()).add(not case.get("checks"))
        if name in ids:
            found.append("another case has this id")
        if key in asked:
            found.append("the same question is already in the file for this risk")
        ids.add(name)
        asked.add(key)
        faults += [f"{name}: {f}." for f in found + case_faults(case)]
    faults += [f"{r}: has no cases yet." for r in risks if r not in by_person]
    faults += [
        f"{r}: some cases use checks and some ask a person. Split it into two risks."
        for r, kinds in by_person.items()
        if len(kinds) > 1
    ]
    return faults


# --- Output -------------------------------------------------------------------------------------


def pct(x: float) -> str:
    return f"{100 * x:.4g}%"


def sizes(risks: dict[str, float]) -> list[str]:
    out = [
        "Cases needed to show each pass mark:",
        "| Risk | Pass mark | Still lets through | If none go wrong | If 1 does | If up to 3 do |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for risk, mark in risks.items():
        counts = " | ".join(f"{needed(mark, k):,}" for k in (0, 1, 3))
        out.append(f"| {risk} | {pct(mark)} | up to 1 in {1 / (1 - mark):,.4g} | {counts} |")
    return [
        *out,
        "Decide the number before testing. With no room for a miss, a good feature often fails.",
        "This holds only for questions like the ones in the test, each a separate one.",
    ]


def seen(right: int, total: int, risks: dict[str, float]) -> list[str]:
    wrong = total - right
    out = [
        "",
        f"What {right:,} right out of {total:,} shows: at least {pct(shown(total, wrong))} right "
        "(with 95% confidence), and no more than that.",
    ]
    for risk, mark in risks.items():
        if wrong <= allowed(total, mark):
            out.append(f"- {risk}: enough to show {pct(mark)}, if the mark was set before testing.")
        else:
            out.append(
                f"- {risk}: doesn't show {pct(mark)}. With {wrong:,} wrong, that takes "
                f"{needed(mark, wrong):,} cases."
            )
    return [
        *out,
        "If the mark is being chosen now, test it on new cases. Don't add to these ones.",
    ]


def progress(cases: list[dict], risks: dict[str, float], path: str) -> list[str]:
    out, gates = ["", "Cases so far:"], []
    for risk, mark in risks.items():
        mine = [c for c in cases if c["risk"] == risk]
        n, k, person = len(mine), allowed(len(mine), mark), not mine[0]["checks"]
        todo = sum(TODO in json.dumps(c) for c in mine)
        line = f"- {risk}: {n:,}, {'marked by a person' if person else 'checked by script'}. "
        if k < 0:
            line += f"TOO FEW: even all right would only show {pct(shown(n, 0))}."
        else:
            line += f"Enough: passes with at most {k:,} wrong."
        out.append(line + (f" {todo:,} still marked {TODO}." if todo else ""))
        if not person:
            gates.append(f"--min {risk}={math.floor(10_000 * (n - max(k, 0)) / n) / 10_000:g}")
    if gates:
        command = f"python evals/harness.py --cases {shlex.quote(path)} --runs runs.jsonl"
        out += [
            "",
            "To score recorded replies with the harness (rerun this script as you add cases):",
            f"{command} {' '.join(gates)}",
        ]
        if any("TOO FEW" in line for line in out):
            out.append("Until there are enough cases, a pass there doesn't show the pass mark.")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("cases", nargs="?")
    ap.add_argument("--risk", action="append", required=True, metavar="NAME=MARK%")
    ap.add_argument("--seen", metavar="RIGHT/TOTAL", help="a result you already have")
    a = ap.parse_args()
    try:
        pairs = [parse_risk(r) for r in a.risk]
        risks = dict(pairs)
        if len(risks) != len(pairs):
            raise ValueError("The same --risk is given twice.")
        out, cases = sizes(risks), load(a.cases) if a.cases else []
        if a.seen:
            out += seen(*parse_seen(a.seen), risks)
    except ValueError as e:
        sys.exit(f"Can't check this plan: {e}")
    faults = review(cases, risks) if cases else []
    if faults:
        out += ["", f"FIX THESE FIRST ({len(faults)}):", *(f"- {f}" for f in faults)]
    elif cases:
        out += progress([c for _, c in cases], risks, a.cases)
    print("\n".join(out))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
