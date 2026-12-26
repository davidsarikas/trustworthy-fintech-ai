"""Checks for the launch bar and for every decision the policy can give."""

import copy
import subprocess
import sys
from datetime import date
from pathlib import Path

import autonomy_policy as ap
import pytest

HERE = Path(__file__).parent
EXAMPLE = HERE.parent / "examples" / "autonomy-policy.yaml"
TODAY = date(2026, 12, 26)


@pytest.fixture
def p():
    return copy.deepcopy(ap.load(EXAMPLE))


@pytest.fixture
def on(p, monkeypatch):
    """The example policy, switched on, on a fixed day."""
    real = ap.check
    monkeypatch.setattr(ap, "check", lambda x, today=TODAY: real(x, today))
    p["enabled"] = True
    return p


def action(p, name):
    return next(a for a in p["actions"] if a["name"] == name)


def test_example_is_ready_and_switched_off(p):
    assert ap.check(p, TODAY) == ([], [])
    assert p["enabled"] is False


@pytest.mark.parametrize(
    "change, words",
    [
        (lambda p: p.update(log_every_action=False), "logged"),
        (lambda p: p.update(customer_told_its_ai=False), "aren't told"),
        (lambda p: p.update(customer_can_reach_a_person=False), "reach a person"),
        (lambda p: p.update(review_by="2026-12-01"), "review date"),
        (lambda p: p["kill_switch"].update(last_tested="2027-01-05"), "in the future"),
        (lambda p: action(p, "refund_small_fee").update(reversible=False), "can't be reversed"),
        (lambda p: action(p, "refund_dispute").update(max_per_day=1), "daily limit"),
        (lambda p: p["tests"][0].update(result=0.96), "missed its pass mark"),
        (lambda p: p["tests"][1].update(result=0.01), "missed its pass mark"),
        (lambda p: p["tests"][0].update(cases=30), "30 cases"),
        (
            lambda p: action(p, "freeze_account").update(
                who_decides="alone", customer_gets_reason=True, customer_can_challenge=True
            ),
            "no member of staff",
        ),
    ],
)
def test_each_blocker(p, change, words):
    change(p)
    stop, _ = ap.check(p, TODAY)
    assert len(stop) == 1 and words in stop[0]


def test_missing_answers_are_unknown_never_a_pass(p):
    for key in [k for k in p if k != "actions"]:
        q = {k: v for k, v in p.items() if k != key}
        assert ap.check(q, TODAY)[1], key
        assert ap.check(q | {key: ap.UNKNOWN}, TODAY)[1], key
    for key in ("affects", "who_decides", "max_each", "max_per_day", "reversible"):
        q = copy.deepcopy(p)
        del action(q, "refund_dispute")[key]
        assert ap.check(q, TODAY)[1], key


def test_report_offers_a_launch_only_when_ready(p):
    p["review_by"] = "2099-01-01"
    assert "launch as described" in ap.report(p)
    p["owner"] = ap.UNKNOWN
    assert "Launching isn't one of them" in ap.report(p)


def test_no_tests_lists_each_missing_one_once(p):
    p["tests"] = ap.UNKNOWN
    # accuracy for three live actions, manipulation for the two that move money, one handover
    assert len(ap.check(p, TODAY)[1]) == 6


def test_each_action_needs_the_right_tests(p):
    p["tests"] = [t for t in p["tests"] if t["kind"] != "manipulation"]
    assert "trick it" in " ".join(ap.check(p, TODAY)[1])
    p["tests"][0]["covers"] = "refund_dispute"
    assert "test: does it get 'explain_payment' right?" in ap.check(p, TODAY)[1]


@pytest.mark.parametrize(
    "name, kw, want",
    [
        ("explain_payment", {}, "allow"),
        ("refund_small_fee", {"amount_": 10}, "allow"),
        ("refund_small_fee", {"amount_": 10.01}, "block"),
        ("refund_small_fee", {"amount_": 10, "spent": 10}, "allow"),
        ("refund_small_fee", {"amount_": 10, "spent": 10.01}, "block"),
        ("refund_small_fee", {"amount_": 5, "vulnerable": True}, "ask_staff"),
        ("refund_small_fee", {"amount_": 50, "vulnerable": True}, "block"),
        ("explain_payment", {"vulnerable": True}, "allow"),
        ("refund_dispute", {"amount_": 100}, "ask_staff"),
        ("freeze_account", {}, "block"),
        ("send_crypto", {}, "block"),
        ("refund_small_fee", {}, "block"),
        ("refund_small_fee", {"amount_": 0}, "block"),
        ("refund_small_fee", {"amount_": -5}, "block"),
        ("refund_small_fee", {"amount_": 5, "spent": -100}, "block"),
        ("refund_small_fee", {"amount_": float("nan")}, "block"),
        ("refund_small_fee", {"amount_": 5, "spent": float("nan")}, "block"),
        ("refund_small_fee", {"amount_": float("inf")}, "block"),
    ],
)
def test_decide(on, name, kw, want):
    assert ap.decide(on, name, **kw)[0] == want


def test_decide_blocks_when_off_or_not_ready(on):
    assert ap.decide(on | {"enabled": False}, "explain_payment")[0] == "block"
    assert ap.decide(on | {"enabled": ap.UNKNOWN}, "explain_payment")[0] == "block"
    assert ap.decide(on | {"owner": ap.UNKNOWN}, "explain_payment")[0] == "block"
    on["tests"][0]["result"] = 0.5
    assert ap.decide(on, "explain_payment")[0] == "block"


@pytest.mark.parametrize(
    "bad",
    [
        "",
        "- a\n- b",
        "a:\tb",
        "a: 1\na: 2",
        "a: [1, 2]",
        "a: {b: 1}",
        "a: &x 1",
        "a: |\n  text",
        "a: yes",
        "a: No",
        "a: null",
        "a:",
        'a: "open',
        "a: 1\n   b: 2",
        "a:\n  b: 1\n c: 2",
        "a: 1,000",
        "a: 010",
        "just words",
        "a: b: c",
    ],
)
def test_reader_refuses_what_it_does_not_understand(bad):
    with pytest.raises(ValueError):
        ap.parse(bad)


def test_reader_understands():
    text = "a: \"x: # y\"  # note\nb: 'it''s'\nc:\n  - one\n  - d: 1.5\n    e: false\nf: 2027-03-31"
    assert ap.parse(text) == {
        "a": "x: # y",
        "b": "it's",
        "c": ["one", {"d": 1.5, "e": False}],
        "f": "2027-03-31",
    }


@pytest.mark.parametrize(
    "old, new",
    [
        ("owner:", "ownr:"),  # a misspelt name is never ignored
        ("max_each: 10\n", "max_each: ten\n"),
        ("max_each: 10\n", "max_each: -1\n"),
        ("who_decides: alone", "who_decides: nobody"),
        ("anything_not_listed: block", "anything_not_listed: allow"),
        ("review_by: 2027-03-31", "review_by: 2027-02-30"),
        ("result: 0.99", "result: 99"),
        ("covers: everything", "covers: something_else"),
        ("name: refund_dispute", "name: refund_small_fee"),
    ],
)
def test_mistakes_in_the_file_are_errors(tmp_path, old, new):
    text = EXAMPLE.read_text(encoding="utf-8")
    assert old in text
    f = tmp_path / "p.yaml"
    f.write_text(text.replace(old, new, 1), encoding="utf-8")
    with pytest.raises(ValueError):
        ap.load(f)


def test_command_line(tmp_path):
    def run(*args):
        return subprocess.run(
            [sys.executable, HERE / "autonomy_policy.py", *args], capture_output=True, text=True
        )

    broken = tmp_path / "p.yaml"
    broken.write_text("nonsense", encoding="utf-8")
    r = run("decide", str(broken), "--action", "refund")
    assert r.returncode == 1 and r.stderr.startswith("block:")
    r = run("check", str(EXAMPLE))
    assert r.stdout.startswith("VERDICT: ") and "doesn't mean the feature is compliant" in r.stdout
