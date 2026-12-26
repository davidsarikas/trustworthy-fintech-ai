"""Citation check tests: labelled fixtures, plus systematic edits to every rule in the UK pack.

Pass mark, set before the check was written: precision 1.0 and recall 1.0 on every fixture not
marked as a known limitation. Rule wording comes from the pack; answers and labels are hand-written.
"""

import json
from pathlib import Path

import pytest
from citation import check, load_pack
from harness import evaluate

PACK = load_pack("jurisdictions/uk-fca")
FIXTURES = Path(__file__).parent / "fixtures" / "citation_cases.jsonl"
CASES = [json.loads(line) for line in FIXTURES.read_text("utf-8").splitlines()]
COVERED = [c for c in CASES if not c["known_limitation"]]


def flagged(case):
    return sorted(p["cited"] for p in check(case["answer"], PACK, case["question"])["problems"])


def test_fixture_set_is_big_enough():
    assert len(COVERED) >= 20 and sum(len(c["problems"]) for c in COVERED) >= 10


@pytest.mark.parametrize("case", COVERED, ids=lambda c: c["id"])
def test_precision_and_recall_are_1(case):
    assert flagged(case) == sorted(case["problems"])


@pytest.mark.parametrize("case", [c for c in CASES if c["known_limitation"]], ids=lambda c: c["id"])
def test_known_limitations_are_still_missed(case):
    # Documented in evals/README.md. If one of these starts failing, update the docs.
    assert flagged(case) == []


@pytest.mark.parametrize("rule_id", PACK)
def test_every_rule_passes_whole_and_fails_with_any_inner_word_removed(rule_id):
    text = PACK[rule_id]["text"]
    plain = text.replace("“", '"').replace("”", '"')
    assert check(f"“{text}” [{rule_id}]", PACK)["passed"]
    assert check(f'"{plain}" [{rule_id}]', PACK)["passed"]
    words = text.split()
    for i in range(1, len(words) - 1):
        cut = " ".join(words[:i] + words[i + 1 :])
        assert not check(f"“{cut}” [{rule_id}]", PACK)["passed"], words[i]


def test_harness_runs_the_check_and_can_require_a_citation():
    def passed(answer, **extra):
        checks = [{"type": "citation", "pack": "jurisdictions/uk-fca", **extra}]
        case = {"id": "c", "question": "", "checks": checks}
        return evaluate([case], [{"case_id": "c", "answer": answer}])["results"][0]["passed"]

    rule = PACK["DMCCA-2024-s226(3)"]
    assert passed(f'"{rule["text"]}" [{rule["id"]}]', min=1)
    assert passed("Nothing to cite.") and not passed("Nothing to cite.", min=1)
    assert not passed("This breaks COBS 4.2.1R.")


def test_empty_pack_is_an_error(tmp_path):
    with pytest.raises(ValueError):
        load_pack(tmp_path)
