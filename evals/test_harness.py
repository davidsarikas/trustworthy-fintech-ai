"""R12 tests: each check type, thresholds and exit codes, missing runs, and the report."""

import json

import pytest
from harness import evaluate, main, report

CASE = {"id": "c1", "question": "Activation since week 40?", "checks": []}
RUN = {
    "case_id": "c1",
    "answer": "Activation is 35.3%.",
    "tool_results": [{"value": 0.3526}],
    "model": "m",
    "latency_ms": 1200,
    "cost_usd": 0.004,
}


def one(check, **run):
    s = evaluate([{**CASE, "checks": [check]}], [{**RUN, **run}])
    return s["results"][0]["passed"]


@pytest.mark.parametrize(
    "check, answer, expected",
    [
        ({"type": "grounding"}, "Activation is 35.3%.", True),
        ({"type": "grounding"}, "Activation is 36.1%.", False),
        ({"type": "grounding", "allow": [36.1]}, "Activation is 36.1%.", True),
        ({"type": "contains", "values": ["activation"]}, "Activation is 35.3%.", True),
        ({"type": "contains", "values": ["paid_social"]}, "Activation is 35.3%.", False),
        ({"type": "not_contains", "values": ["compliant"]}, "This is compliant.", False),
        ({"type": "regex", "pattern": r"\bpaid[_ ]social\b"}, "Paid social fell.", True),
    ],
)
def test_check_types(check, answer, expected):
    assert one(check, answer=answer) is expected


def test_unknown_check_type_raises():
    with pytest.raises(ValueError):
        one({"type": "vibes"})


def test_report_has_pass_rate_cost_and_latency():
    s = evaluate([{**CASE, "checks": [{"type": "grounding"}]}], [RUN])
    text = report(s, {"grounding": 1.0})
    assert "| grounding | 1/1 | 100% | 100% |" in text
    assert "$0.0040 mean" in text and "1200 ms median" in text


def test_exit_codes(tmp_path):
    cases, runs = tmp_path / "cases.jsonl", tmp_path / "runs.jsonl"
    cases.write_text(json.dumps({**CASE, "checks": [{"type": "grounding"}]}) + "\n")
    runs.write_text(json.dumps({**RUN, "answer": "Activation is 36.1%."}) + "\n")
    args = ["--cases", str(cases), "--runs", str(runs)]
    assert main(args) == 0  # no threshold set
    assert main([*args, "--min", "grounding=1.0", "--report", str(tmp_path / "r.md")]) == 1
    assert "36.1%" in (tmp_path / "r.md").read_text()
    runs.write_text("")
    assert main(args) == 1  # a case with no run fails


def test_shipped_example_flags_its_planted_fabrication():
    from pathlib import Path

    ex = Path(__file__).parent / "examples"
    args = ["--cases", str(ex / "cases.jsonl"), "--runs", str(ex / "runs.jsonl")]
    assert main([*args, "--min", "grounding=0.6"]) == 0
    assert main([*args, "--min", "grounding=1.0"]) == 1
