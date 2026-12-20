"""R13 tests: parsing edge cases, plus precision and recall on seeded fabrications.

Fixture tool_results were captured from mcp/fintech-data on the seed-42 dataset; the answers
and their labels (which numbers are fabricated) were written by hand.
"""

import json
from pathlib import Path

import pytest
from grounding import check, numbers_in

CASES = [
    json.loads(line)
    for line in (Path(__file__).parent / "fixtures" / "grounding_cases.jsonl").open()
]


def flagged(case):
    return set(check(case["answer"], case["tool_results"], case["question"])["ungrounded"])


def precision_recall(cases):
    tp = fp = fn = 0
    for c in cases:
        got, want = flagged(c), set(c["fabricated"])
        tp, fp, fn = tp + len(got & want), fp + len(got - want), fn + len(want - got)
    return tp / (tp + fp), tp / (tp + fn)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("41.5%", [(41.5, 1, "%")]),
        ("down 6.2pp", [(6.2, 1, "pp")]),
        ("£2,046,375.25", [(2046375.25, 2, "")]),
        ("£2.05m and 8.5k", [(2.05, 2, "m"), (8.5, 1, "k")]),
        ("−£7.01", [(7.01, 2, "")]),
        ("about 14x", [(14, 0, "x")]),
        ("P07 EXP-01 Q4 GBP-PLN R13", []),
        ("on 2026-01-04", []),
        ("weeks 30–39", [(30, 0, ""), (39, 0, "")]),
        ("1,234 users.", [(1234, 0, "")]),
    ],
)
def test_numbers_in(text, expected):
    assert [(n["value"], n["decimals"], n["unit"]) for n in numbers_in(text)] == expected


def test_precision_and_recall_on_seeded_fabrications():
    covered = [c for c in CASES if not c["known_limitation"]]
    assert len(covered) >= 12 and sum(len(c["fabricated"]) for c in covered) >= 6
    assert precision_recall(covered) == (1.0, 1.0)


def test_known_limitation_coincidental_match_is_missed():
    # Documented in evals/README.md. If this starts passing, update the docs.
    (case,) = [c for c in CASES if c["known_limitation"]]
    assert flagged(case) == set()
    precision, recall = precision_recall(CASES)
    assert precision == 1.0 and recall < 1.0


def test_question_numbers_and_allow_list_are_not_flagged():
    assert check("Since week 40, nothing changed.", [], question="since week 40?")["passed"]
    assert check("Target is 25%.", [], allow=[25])["passed"]
    assert not check("Target is 25%.", [])["passed"]


def test_small_integers_exempt_only_when_bare():
    r = check("The top 3 segments, 3% of volume.", [])
    assert [(n["text"], n["status"]) for n in r["numbers"]] == [
        ("3", "exempt"),
        ("3%", "ungrounded"),
    ]
