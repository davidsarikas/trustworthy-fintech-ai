"""R10 offline tests: the shared loop with this agent's method and tools, the ranking check, and
replay of the recorded live run. No API key."""

import json
import re
import subprocess
import sys
from types import SimpleNamespace as NS

import anyio
import commercial_analyst as ca
import pytest

sys.path.insert(0, str(ca.ROOT / "evals"))
from grounding import check  # noqa: E402
from harness import main as harness  # noqa: E402

CASES = [json.loads(x) for x in (ca.EVALS / "cases.jsonl").read_text().splitlines()]


def reply(*blocks, stop="end_turn"):
    usage = NS(input_tokens=1000, output_tokens=200)
    return NS(content=list(blocks), stop_reason=stop, usage=usage, model=ca.MODEL)


def test_agent_uses_its_own_method_tools_and_model(tmp_path, monkeypatch):
    gen = ca.ROOT / "datasets" / "quillfinch" / "generate.py"
    subprocess.run([sys.executable, gen, "--seed", "42", "--out", tmp_path], check=True)
    monkeypatch.setenv("QUILLFINCH_DATA", str(tmp_path))
    use = NS(type="tool_use", id="t1", name="unit_economics", input={"group_by": "partner_id"})
    answer = "P07 cost 95.00 to win and has earned 4.65 each: 58,818 lost so far."
    replies = [reply(use, stop="tool_use"), reply(NS(type="text", text=answer))]
    sent = []

    async def create(**kw):
        sent.append(kw)
        return replies.pop(0)

    client = NS(beta=NS(messages=NS(create=create)))
    system = ca.system_prompt()
    rec = anyio.run(
        lambda: ca.base.run(
            "Which partners lose money?", client, ca.MODEL, system=system, allowed=ca.TOOLS
        )
    )
    assert {t["name"] for t in sent[0]["tools"]} == set(ca.TOOLS)
    assert sent[0]["system"].startswith("# Unit economics review")
    assert "You are commercial-analyst" in sent[0]["system"]
    assert check(rec["answer"], rec["tool_results"])["passed"]
    assert rec["cost_usd"] == pytest.approx(2 * (4000 + 4000) / 1e6)


def test_ranking_check_needs_the_biggest_leak_first():
    pattern = next(
        c["pattern"]
        for case in CASES
        if case["id"] == "rank-the-leaks"
        for c in case["checks"]
        if c["type"] == "regex"
    )
    assert re.search(pattern, "1. PLN corridors\n2. Partner P07\n3. P04 disputes")
    assert not re.search(pattern, "1. P07\n2. PLN corridors\n3. P04 disputes\nPLN, P07, P04")
    assert not re.search(pattern, "1. PLN corridors\n2. P04 disputes\n3. P07")


def test_cases_cover_the_commercial_patterns():
    assert {"P3", "P4", "P5"} <= {p for c in CASES for p in c["pattern"].split(",")}
    assert all(any(ch["type"] == "grounding" for ch in c["checks"]) for c in CASES)


def test_replay_reproduces_the_recorded_report(tmp_path):
    # Whether the run met its thresholds is recorded in STATUS.md, not asserted here.
    runs = ca.EVALS / "runs.jsonl"
    if not runs.exists():
        pytest.skip("No recorded live run yet: run `commercial_analyst.py eval` with API access.")
    thresholds = json.loads((ca.EVALS / "thresholds.json").read_text())
    mins = [x for k, v in thresholds.items() for x in ("--min", f"{k}={v}")]
    out = tmp_path / "replay.md"
    cases = str(ca.EVALS / "cases.jsonl")
    harness(["--cases", cases, "--runs", str(runs), "--report", str(out), *mins])
    assert out.read_text() == (ca.EVALS / "runs.md").read_text()
