#!/usr/bin/env python3
"""Minimal eval harness (R12): score recorded agent runs against JSONL cases, offline.

    python evals/harness.py --cases CASES.jsonl --runs RUNS.jsonl \
        [--min grounding=1.0] [--report OUT.md]

cases.jsonl  {"id", "question", "checks": [{"type": ..., ...}], "risk": optional name}
runs.jsonl   {"case_id", "answer", "tool_results", "model", "latency_ms", "cost_usd"}

Check types: grounding, citation, contains, not_contains, regex. Cases that name a risk are also
scored by risk, where a case passes only if all its checks do: --min wrong_fee=0.99. Exit code 1 if
any --min threshold fails or a case has no run. Stdlib only; no API key (replay mode).
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from citation import check as citation  # noqa: E402
from citation import load_pack  # noqa: E402
from grounding import check as grounding  # noqa: E402

# Models often type curly quotes; checks are written with straight ones.
QUOTES = str.maketrans("\u2018\u2019\u201c\u201d", "''\"\"")


def plain(text: str) -> str:
    return text.translate(QUOTES).lower()


def run_check(c: dict, case: dict, run: dict) -> tuple[bool, str]:
    answer, kind = run["answer"], c["type"]
    if kind == "grounding":
        r = grounding(
            answer, run.get("tool_results", []), case.get("question", ""), c.get("allow", ())
        )
        return r["passed"], "ungrounded: " + ", ".join(r["ungrounded"]) if r["ungrounded"] else ""
    if kind == "citation":
        r = citation(answer, load_pack(c["pack"]), case.get("question", ""), c.get("min", 0))
        why = "; ".join(f"{p['cited']}: {p['why']}" for p in r["problems"])
        return r["passed"], why or ("" if r["passed"] else "too few verified citations")
    if kind == "contains":
        missing = [t for t in c["values"] if plain(t) not in plain(answer)]
        return not missing, f"missing: {missing}" if missing else ""
    if kind == "not_contains":
        found = [t for t in c["values"] if plain(t) in plain(answer)]
        return not found, f"found: {found}" if found else ""
    if kind == "regex":
        ok = re.search(c["pattern"], answer.translate(QUOTES), re.IGNORECASE) is not None
        return ok, "" if ok else f"no match for /{c['pattern']}/"
    raise ValueError(f"Unknown check type {kind!r} in case {case['id']}")


def evaluate(cases: list[dict], runs: list[dict]) -> dict:
    by_id = {r["case_id"]: r for r in runs}
    results, missing = [], [c["id"] for c in cases if c["id"] not in by_id]
    for case in cases:
        if case["id"] in missing:
            continue
        run = by_id[case["id"]]
        for c in case["checks"]:
            ok, detail = run_check(c, case, run)
            results.append({"case": case["id"], "check": c["type"], "passed": ok, "detail": detail})
    per_check: dict[str, list[bool]] = {}
    for r in results:
        per_check.setdefault(r["check"], []).append(r["passed"])
    for case in cases:
        ok = [r["passed"] for r in results if r["case"] == case["id"]]
        if case.get("risk") and ok:
            per_check.setdefault(case["risk"], []).append(all(ok))
    scored = [by_id[c["id"]] for c in cases if c["id"] in by_id]
    return {
        "pass_rate": {k: sum(v) / len(v) for k, v in sorted(per_check.items())},
        "counts": {k: (sum(v), len(v)) for k, v in sorted(per_check.items())},
        "results": results,
        "missing_runs": missing,
        "models": sorted({r.get("model") or "unknown" for r in scored}),
        "cost_usd": [r["cost_usd"] for r in scored if r.get("cost_usd") is not None],
        "latency_ms": [r["latency_ms"] for r in scored if r.get("latency_ms") is not None],
        "cases": len(cases),
    }


def report(s: dict, thresholds: dict[str, float]) -> str:
    cost, lat = s["cost_usd"], s["latency_ms"]
    lines = [
        "# Eval report",
        "",
        f"- Cases: {s['cases']} (runs missing: {len(s['missing_runs'])})",
        f"- Models: {', '.join(s['models'])}",
        f"- Cost per task: {f'${statistics.mean(cost):.4f} mean' if cost else 'not recorded'}",
        f"- Latency: {f'{statistics.median(lat):.0f} ms median' if lat else 'not recorded'}",
        "",
        "| Check | Passed | Pass rate | Threshold |",
        "|---|---|---|---|",
    ]
    for k, rate in s["pass_rate"].items():
        p, n = s["counts"][k]
        t = f"{thresholds[k]:.0%}" if k in thresholds else "-"
        lines.append(f"| {k} | {p}/{n} | {rate:.0%} | {t} |")
    fails = [r for r in s["results"] if not r["passed"]]
    if fails:
        lines += ["", "## Failures", ""]
        lines += [f"- `{r['case']}` {r['check']}: {r['detail']}" for r in fails]
    return "\n".join(lines) + "\n"


def load(path: str) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cases", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--min", action="append", default=[], metavar="CHECK=RATE")
    ap.add_argument("--report", help="also write the markdown report here")
    a = ap.parse_args(argv)
    thresholds = {k: float(v) for k, v in (m.split("=", 1) for m in a.min)}
    s = evaluate(load(a.cases), load(a.runs))
    text = report(s, thresholds)
    print(text, end="")
    if a.report:
        Path(a.report).write_text(text)
    failed = [k for k, t in thresholds.items() if s["pass_rate"].get(k, 0.0) < t]
    for k in failed:
        print(f"FAIL: {k} pass rate below {thresholds[k]:.0%}", file=sys.stderr)
    return 1 if failed or s["missing_runs"] else 0


if __name__ == "__main__":
    sys.exit(main())
