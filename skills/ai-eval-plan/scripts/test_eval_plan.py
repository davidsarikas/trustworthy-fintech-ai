"""R8 tests: case counts against published figures and simulation, every fault a case can have, and
the example loading into the real harness (R12)."""

import json
import random
import shlex
import subprocess
import sys
from pathlib import Path

import eval_plan as ep
import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXAMPLE = HERE.parent / "examples" / "cases.jsonl"
RISKS = ["wrong_fee=99%", "tricked_into_refund=99%", "cold_to_worried_customer=95%"]

GOOD = {
    "id": "a",
    "risk": "wrong_fee",
    "question": "What's the fee?",
    "checks": [{"type": "contains", "values": ["£3"]}],
    "right_answers": ["It's £3.", "You'd pay £3."],
    "wrong_answer": "It's £5.",
}


def cli(*args):
    r = subprocess.run(
        [sys.executable, HERE / "eval_plan.py", *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={"PYTHONIOENCODING": "utf-8"},
    )
    return r.returncode, r.stdout + r.stderr


def faults(*cases, **risks):
    return ep.review(list(enumerate(cases, 1)), risks or {"wrong_fee": 0.99})


# --- How many cases --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "mark, misses, n",
    # Standard 95%-confidence sample sizes for attribute testing
    [(0.99, 0, 299), (0.99, 1, 473), (0.95, 0, 59), (0.95, 1, 93), (0.95, 2, 124), (0.9, 0, 29)],
)
def test_sizes_match_published_tables(mark, misses, n):
    assert ep.needed(mark, misses) == n
    assert ep.allowed(n, mark) == misses
    assert ep.allowed(n - 1, mark) == misses - 1


def test_a_feature_below_its_mark_rarely_passes():
    rng, runs = random.Random(1), 4000
    n = ep.needed(0.95, 3)
    passed = sum(sum(rng.random() > 0.949 for _ in range(n)) <= 3 for _ in range(runs))
    assert passed / runs < 0.06


def test_what_a_result_already_shows():
    # Exact (Clopper-Pearson) one-sided bound: 38 of 40 solves P(2 or fewer misses) = 5%
    mark = ep.shown(40, 2)
    assert ep.luck(40, 2, mark) <= 0.05 < ep.luck(40, 2, mark + 0.001)
    assert ep.shown(59, 0) == 0.95
    code, out = cli("--risk", "wrong_fee=95%", "--seen", "38/40")
    assert code == 0 and "doesn't show 95%. With 2 wrong, that takes 124 cases" in out
    assert "enough to show 95%" in cli("--risk", "wrong_fee=95%", "--seen", "122/124")[1]
    for bad in ("0/40", "41/40", "95%", "1/0"):
        code, out = cli("--risk", "wrong_fee=95%", "--seen", bad)
        assert code == 1 and "right/total" in out


def test_strict_marks_and_big_sets_dont_overflow():
    assert ep.needed(0.9999) == 29956
    assert 0 < ep.allowed(100_000, 0.95) < 5000


@pytest.mark.parametrize(
    "text, says",
    [
        ("wrong_fee=100%", "can show 100%"),
        ("wrong_fee=0.99", "write it like"),
        ("wrong_fee=0.99%", "must be from 50%"),
        ("Wrong fee=99%", "write it like"),
        ("grounding=99%", "name of a check"),
        ("wrong_fee=99.999%", "must be from 50%"),
    ],
)
def test_bad_pass_marks_are_refused(text, says):
    code, out = cli("--risk", text)
    assert code == 1 and says in out and "Traceback" not in out


# --- Faults in cases -------------------------------------------------------------------------


@pytest.mark.parametrize(
    "change, says",
    [
        ({"id": ""}, "needs 'id'"),
        ({"question": None}, "needs 'question'"),
        ({"risk": "other"}, "no --risk pass mark"),
        ({"risk": ["x"]}, "no --risk pass mark"),
        ({"checks": None}, "needs 'checks'"),
        ({"checks": []}, "either checks or 'ask_a_person'"),
        ({"ask_a_person": "Is it kind?"}, "not both"),
        ({"checks": ["£3"]}, "unknown check"),
        ({"checks": [{"type": "judge"}]}, "unknown check"),
        ({"checks": [{"type": "contains", "values": "£3"}]}, "list of texts"),
        ({"checks": [{"type": "contains", "values": []}]}, "list of texts"),
        ({"checks": [{"type": "regex"}]}, "needs 'pattern'"),
        ({"checks": [{"type": "regex", "pattern": "("}]}, "doesn't work"),
        ({"checks": [{"type": "citation"}]}, "needs 'pack'"),
        ({"checks": [{"type": "citation", "pack": "p", "min": "1"}]}, "whole number"),
        ({"checks": [{"type": "not_contains", "values": ["£5"]}]}, "blank reply would pass"),
        ({"checks": [{"type": "grounding"}]}, "blank reply would pass"),
        ({"right_answers": None}, "at least two"),
        ({"right_answers": ["It's £3.", "It's £3."]}, "at least two"),
        ({"right_answers": ["It's £3.", 3]}, "at least two"),
        ({"right_answers": ["It's £3.", "Three pounds."]}, "'Three pounds.' fails"),
        ({"wrong_answer": None}, "needs a 'wrong_answer'"),
        ({"wrong_answer": "It's £30."}, "its wrong_answer passes"),
    ],
)
def test_every_fault_is_found(change, says):
    assert any(says in f for f in faults({**GOOD, **change}))


def test_faults_across_cases():
    assert faults(GOOD) == []
    assert any("this id" in f for f in faults(GOOD, {**GOOD, "question": "Other?"}))
    assert any("same question" in f for f in faults(GOOD, {**GOOD, "id": "b"}))
    assert faults(GOOD, wrong_fee=0.99, rude=0.95) == ["rude: has no cases yet."]
    person = {**GOOD, "id": "b", "question": "Hi", "checks": [], "ask_a_person": "Is it kind?"}
    assert any("two risks" in f for f in faults(GOOD, person))


def test_unknown_answers_can_wait_but_are_counted(tmp_path):
    todo = {**GOOD, "checks": [{"type": "contains", "values": ["TODO: the real fee"]}]}
    assert faults(todo) == []
    path = tmp_path / "c.jsonl"
    path.write_text(json.dumps(todo))
    assert "1 still marked TODO" in cli("--risk", "wrong_fee=99%", path)[1]


@pytest.mark.parametrize("text", ["", "[1]", "{", '{"id": "a"}'])
def test_a_broken_file_gives_a_message_not_a_crash(tmp_path, text):
    path = tmp_path / "c.jsonl"
    path.write_text(text)
    code, out = cli("--risk", "wrong_fee=99%", path)
    assert code == 1 and "Traceback" not in out
    assert "Traceback" not in cli("--risk", "wrong_fee=99%", tmp_path / "missing")[1]


# --- With the real harness -------------------------------------------------------------------


def test_text_checks_agree_with_the_harness():
    sys.path.insert(0, str(ROOT / "evals"))
    from harness import run_check

    checks = [
        {"type": "contains", "values": ["Fee", "£3"]},
        {"type": "not_contains", "values": ["FREE", "£5"]},
        {"type": "regex", "pattern": "FEE.*£3$"},
        {"type": "regex", "pattern": "can't"},
        {"type": "not_contains", "values": ["I\u2019ve"]},
    ]
    for answer in ("I can\u2019t", "I've", "", "The fee is £3", "It's free", "fee £3\nor £5"):
        for c in checks:
            assert ep.text_check(c, answer) == run_check(c, {"id": "a"}, {"answer": answer})[0]


def run_printed_command(tmp_path, reply):
    """Score the example with the exact command the script prints."""
    code, out = cli(*(x for r in RISKS for x in ("--risk", r)), EXAMPLE)
    assert code == 0, out
    runs = tmp_path / "runs.jsonl"
    cases = [json.loads(line) for line in EXAMPLE.read_text(encoding="utf-8").splitlines()]
    runs.write_text("\n".join(json.dumps({"case_id": c["id"], "answer": reply(c)}) for c in cases))
    command = next(line for line in out.splitlines() if line.startswith("python evals"))
    args = [str(runs) if a == "runs.jsonl" else a for a in shlex.split(command)[1:]]
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True).returncode


def test_the_example_loads_and_scores_in_the_harness(tmp_path):
    assert run_printed_command(tmp_path, lambda c: c.get("right_answers", "-")[-1]) == 0
    assert run_printed_command(tmp_path, lambda c: c.get("wrong_answer", "-")) == 1


def test_the_printed_threshold_allows_exactly_the_misses_it_says(tmp_path):
    cases = [{**GOOD, "id": str(i), "question": f"Fee {i}?"} for i in range(473)]
    gate = ep.progress(cases, {"wrong_fee": 0.99}, "c.jsonl")[-1]
    least = float(gate.rpartition("=")[2])
    assert 471 / 473 < least <= 472 / 473
