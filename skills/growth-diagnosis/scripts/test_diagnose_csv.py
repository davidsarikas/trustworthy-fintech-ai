import csv
import random
import subprocess
import sys
from pathlib import Path

import pytest
from diagnose_csv import diagnose, list_columns

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "datasets" / "quillfinch" / "out"


@pytest.fixture(scope="module")
def signups():
    """The export a product team would have: one row per customer, straight from Quillfinch."""
    if not (OUT / "customers.csv").exists():
        gen = ROOT / "datasets" / "quillfinch" / "generate.py"
        subprocess.run([sys.executable, str(gen), "--seed", "42"], check=True)
    steps: dict[str, dict[str, str]] = {}
    with open(OUT / "onboarding_events.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            steps.setdefault(r["customer_id"], {})[r["step"]] = r["event_date"]
    keep = ("customer_id", "signup_date", "segment", "country", "channel", "partner_id", "plan")
    with open(OUT / "customers.csv", newline="", encoding="utf-8") as f:
        return [
            {
                **{k: c[k] for k in keep},
                "submitted": str(int("kyc_submitted" in steps[c["customer_id"]])),
                "approved": str(int("kyc_approved" in steps[c["customer_id"]])),
                "activated_at": steps[c["customer_id"]].get("first_transfer", ""),
            }
            for c in csv.DictReader(f)
        ]


def test_finds_the_planted_mix_shift_and_its_start_week(signups):
    text = diagnose(signups, "signup_date", "activated_at")
    assert text.startswith("VERDICT: MIX SHIFT by channel")
    assert "After:  2025-10-13" in text  # week 40
    assert "Left out as probably unfinished: 2025-12-22" in text
    assert "paid_social: 1,142 to 4,792 (4.2x)" in text


def test_finds_the_planted_approval_collapse_in_one_cell(signups):
    rows = [r for r in signups if r["submitted"] == "1"]
    text = diagnose(rows, "signup_date", "approved")
    assert text.startswith("VERDICT: RATE CHANGE") and "small_business + DE alone" in text
    assert "After:  2025-08-04" in text  # week 30


def test_noise_rarely_raises_a_false_alarm():
    rng, alarms, dropped = random.Random(1), 0, 0
    for _ in range(100):
        rows = [
            {"w": str(w), "seg": rng.choice("abc"), "hit": str(int(rng.random() < 0.4))}
            for w in range(30)
            for _ in range(60)
        ]
        text = diagnose(rows, "w", "hit")
        alarms += "NO CLEAR CHANGE" not in text
        dropped += "Left out" in text
    assert alarms <= 8 and dropped <= 2


def test_summary_table_with_counts_and_a_known_split():
    rows = [
        {"month": m, "channel": c, "signups": n, "activated": h}
        for m, c, n, h in (
            ("2025-01-01", "paid", "1000", "250"),
            ("2025-01-01", "organic", "3000", "1440"),
            ("2025-02-01", "paid", "4000", "1040"),
            ("2025-02-01", "organic", "3000", "1410"),
        )
    ]
    text = diagnose(rows, "month", "activated", n="signups", by="month", split="2025-02-01")
    assert "MIX SHIFT by channel" in text and "42.2% of 4,000" in text and "35.0% of 7,000" in text


def test_yes_no_words_and_blanks():
    rows = [{"w": str(w), "hit": h} for w in range(8) for h in ["Yes", "no", ""] * 40]
    text = diagnose(rows, "w", "hit")
    assert "Skipped 320 rows" in text and "50.0% of" in text


@pytest.mark.parametrize(
    ("kw", "message"),
    [
        ({"when": "nope", "hit": "hit"}, "No column 'nope'"),
        ({"when": "w", "hit": "note"}, "must be 1/0"),
        ({"when": "w", "hit": "hit", "split": "0"}, "--split must fall between"),
    ],
)
def test_bad_input_says_what_to_fix(kw, message):
    rows = [{"w": str(w), "hit": "1", "note": "hello"} for w in range(5)]
    with pytest.raises(ValueError, match=message):
        diagnose(rows, **kw)


def test_column_list_never_shows_individual_values():
    rows = [{"email": f"p{i}@example.invalid", "country": "GB"} for i in range(50)]
    text = list_columns(rows)
    assert "example.invalid" not in text and "country: 1 different (GB)" in text
