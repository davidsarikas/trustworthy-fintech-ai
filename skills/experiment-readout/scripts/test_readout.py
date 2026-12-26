"""R6 tests: the statistics against published figures and simulation, every verdict, the planted
Quillfinch experiments, and bad input."""

import csv
import random
import subprocess
import sys
from pathlib import Path

import pytest
import readout as ro

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXAMPLE = HERE.parent / "examples" / "pricing-page.csv"


def cli(*args):
    r = subprocess.run(
        [sys.executable, HERE / "readout.py", *map(str, args)], capture_output=True, text=True
    )
    return r.returncode, r.stdout + r.stderr


def verdict(control, variant, worth="2pp", *more):
    code, out = cli(
        "--control", f"A={control}", "--variant", f"B={variant}", "--worth", worth, *more
    )
    assert code == 0, out
    return out.splitlines()[0]


# --- Statistics ------------------------------------------------------------------------------


def test_interval_matches_newcombes_published_example():
    # Newcombe (1998), method 10: 56/70 against 48/80 gives 0.0524 to 0.3339
    d, lo, hi = ro.difference(ro.Rate(48, 80), ro.Rate(56, 70))
    assert (round(d, 4), round(lo, 4), round(hi, 4)) == (0.2, 0.0524, 0.3339)


def test_split_check_matches_the_chi_square_table():
    # chi-square 3.841 on 1 degree of freedom has p = 0.05
    n = 10_000
    off = (3.841 * n) ** 0.5 / 2
    assert ro.split_p(n / 2 + off, n / 2 - off) == pytest.approx(0.05, abs=1e-4)
    assert ro.split_p(9000, 1000, 0.9) == pytest.approx(1)


def test_size_needed_matches_the_textbook_formula():
    # 10% to 12%, 5% two-sided, 80% power: (1.96 + 0.8416)^2 x (.09 + .1056) / .02^2 per group
    _, needed = ro.power(ro.Rate(100, 1000), ro.Rate(100, 1000), 0.02)
    assert needed / 2 == pytest.approx(3838, abs=2)
    assert ro.power(ro.Rate(384, 3840), ro.Rate(384, 3840), 0.02)[0] == pytest.approx(
        0.8, abs=0.001
    )


def test_simulated_intervals_hold_the_truth_95_percent_of_the_time():
    rng, hits, runs = random.Random(1), 0, 3000
    for _ in range(runs):
        a = ro.Rate(rng.binomialvariate(400, 0.05), 400) if sys.version_info >= (3, 12) else None
        if a is None:
            pytest.skip("random.binomialvariate needs Python 3.12")
        _, lo, hi = ro.difference(a, ro.Rate(rng.binomialvariate(400, 0.08), 400))
        hits += lo <= 0.03 <= hi
    assert 0.94 <= hits / runs <= 0.965


# --- Verdicts --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("control", "variant", "worth", "more", "expected"),
    [
        ("1000/10000", "1300/10000", "2pp", (), "B WINS on conversion, by at least the 2.0pp"),
        ("1000/10000", "1200/10000", "2pp", (), "B WINS on conversion, but the gain may be small"),
        ("1000/10000", "1010/10000", "2pp", (), "NOT WORTH SHIPPING"),
        ("1000/10000", "1030/10000", "1pp", (), "NO WINNER: THE TEST IS TOO SMALL"),
        ("1000/10000", "1080/10000", "1.3pp", (), "NO WINNER: B may be no better"),
        ("1000/10000", "800/10000", "2pp", (), "B LOSES"),
        ("40/400", "62/400", "2pp", (), "NO WINNER: THE TEST IS TOO SMALL"),
        ("1000/10000", "1300/9000", "2pp", (), "INVALID TEST"),
        ("9000/90000", "1300/10000", "2pp", ("--split", "90/10"), "B WINS"),
        ("1000/10000", "1300/10000", "2pp", ("--planned", "40000"), "NO WINNER: STOPPED EARLY"),
        ("1000/10000", "1300/10000", "2pp", ("--planned", "20000"), "B WINS"),
        ("1300/10000", "1000/10000", "2pp", ("--lower-is-better",), "B WINS"),
        ("1000/10000", "1300/10000", "2pp", ("--lower-is-better",), "B LOSES"),
    ],
)
def test_verdicts(control, variant, worth, more, expected):
    assert expected in verdict(control, variant, worth, *more)


def test_too_small_test_that_looks_significant_is_not_a_win():
    line = verdict("40/400", "62/400")
    assert "WINS" not in line and "overstate the gain" in line
    out = cli("--control", "40/400", "--variant", "62/400", "--worth", "2pp")[1]
    assert "Don't top this one up" in out


def test_guardrails_show_the_worst_case_and_spoil_a_win():
    base = ("--control", "A=1000/10000", "--variant", "B=1300/10000", "--worth", "2pp")
    _, out = cli(*base, "--guardrail", "complaints:lower=100/10000,200/10000")
    assert "BUT complaints GOT WORSE, so it isn't a clean win" in out.splitlines()[0]
    _, out = cli(*base, "--guardrail", "complaints:lower=100/10000,105/10000")
    assert "GOT WORSE" not in out and "no clear harm; could be as bad as +0.3pp" in out
    _, out = cli(*base, "--guardrail", "retained:higher=9000/10000,8500/10000")
    assert "BUT retained GOT WORSE" in out


def test_no_verdict_without_a_smallest_gain_but_a_broken_split_still_shows():
    assert cli("--control", "40/400", "--variant", "62/400")[1].startswith("NO VERDICT YET")
    assert "INVALID TEST" in cli("--control", "40/400", "--variant", "62/600")[1]


def test_invalid_test_never_shows_the_difference():
    out = cli("--control", "637/1491", "--variant", "681/1220", "--worth", "3pp")[1]
    assert "INVALID TEST" in out
    for leak in ("0pp", "%", "WINS", "55.8", "42.7", "13"):
        assert leak not in out


# --- CSV and the planted experiments ---------------------------------------------------------


@pytest.fixture(scope="module")
def experiments(tmp_path_factory):
    out = tmp_path_factory.mktemp("q")
    gen = ROOT / "datasets" / "quillfinch" / "generate.py"
    subprocess.run([sys.executable, gen, "--seed", "42", "--out", out], check=True)

    def rows(name):
        with open(out / f"{name}.csv", newline="") as f:
            return list(csv.DictReader(f))

    steps, disputed = {}, {d["customer_id"] for d in rows("disputes")}
    for e in rows("onboarding_events"):
        steps.setdefault(e["customer_id"], set()).add(e["step"])
    customers = {c["customer_id"]: c for c in rows("customers")}
    files = {}
    for a in rows("experiment_assignments"):
        c = a["customer_id"]
        files.setdefault(a["experiment_id"], []).append({
            "customer_id": c,
            "variant": a["variant"],
            "assigned_date": a["assigned_date"],
            "country": customers[c]["country"],
            "segment": customers[c]["segment"],
            "submitted_kyc": str(int("kyc_submitted" in steps[c])),
            "activated": str(int("first_transfer" in steps[c])),
            "had_dispute": str(int(c in disputed)),
        })  # fmt: skip
    for name, data in files.items():
        with open(out / f"{name}-people.csv", "w", newline="") as f:
            w = csv.DictWriter(f, data[0], lineterminator="\n")
            w.writeheader()
            w.writerows(data)
    return out


def test_p6_the_real_winner_is_called(experiments):
    code, out = cli(
        experiments / "EXP-01-people.csv", "--group", "variant", "--control", "A", "--metric",
        "activated", "--worth", "3pp", "--guardrail", "had_dispute:lower", "--id", "customer_id",
    )  # fmt: skip
    assert code == 0 and "B WINS on activated, by at least the 3.0pp" in out
    assert "A 44.1%, B 54.9%" in out and "between +7.1pp and +14.5pp" in out


def test_p7_the_fake_winner_is_refused_and_the_fault_located(experiments):
    assert (experiments / "EXP-02-people.csv").read_bytes() == EXAMPLE.read_bytes()
    code, out = cli(
        EXAMPLE, "--group", "variant", "--control", "A", "--metric", "activated",
        "--worth", "3pp", "--by", "submitted_kyc",
    )  # fmt: skip
    assert code == 0 and out.startswith("VERDICT: INVALID TEST") and "WINS" not in out
    assert "| 0 | 331 | 0 | NO |" in out and "| 1 | 1,160 | 1,220 | yes |" in out


def test_no_output_ever_contains_a_row():
    for args in ((), ("--group", "variant", "--control", "A", "--metric", "activated")):
        out = cli(EXAMPLE, *args)[1]
        with open(EXAMPLE, newline="") as f:
            assert not any(r["customer_id"] in out for r in csv.DictReader(f))
    assert "- variant: groups A, B" in cli(EXAMPLE)[1]


def write(path, rows, header="id,group,x"):
    path.write_text(header + "\n" + "\n".join(rows) + "\n")
    return path


def test_averages_people_in_both_groups_and_blank_groups(tmp_path):
    rng = random.Random(3)
    rows = [f"a{i},A,£{rng.gauss(10, 3):.2f}" for i in range(1000)]
    rows += [f"b{i},B,£{rng.gauss(12, 3):.2f}" for i in range(1000)]
    f = write(tmp_path / "t.csv", [*rows, "a1,B,5", "z,,5"])
    base = (f, "--group", "group", "--control", "A", "--metric", "x", "--worth", "1")
    _, out = cli(*base, "--id", "id")
    assert "B WINS on x, by at least the 1.00" in out
    assert "1 people were in both groups" in out and "1 people have no group" in out
    f = write(tmp_path / "t.csv", [*rows, "a1,A,5"])
    assert "one row per person" in cli(*base, "--id", "id")[1]


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (("--control", "A=40/400"), "Give a CSV"),
        (("--control", "A=500/400", "--variant", "B=62/400"), "between 0 and"),
        (("--control", "A=ten", "--variant", "B=62/400"), "look like 62/400"),
        (("--control", "A=4/40", "--variant", "B=6/40", "--worth", "2"), "For 3 points, use 3pp"),
        (("--control", "A=4/40", "--variant", "B=6/40", "--worth", "2%"), "--worth needs"),
        (("--control", "A=4/40", "--variant", "B=6/40", "--split", "half"), "--split needs"),
        (("--control", "A=0/400", "--variant", "B=0/400", "--guardrail", "x"), "direction"),
        ((EXAMPLE, "--group", "nope", "--control", "A", "--metric", "activated"), "No column"),
        ((EXAMPLE, "--group", "country", "--control", "GB", "--metric", "activated"), "exactly 2"),
        (
            (EXAMPLE, "--group", "variant", "--control", "C", "--metric", "activated"),
            "one of: A, B",
        ),
        ((EXAMPLE, "--group", "variant", "--control", "A", "--metric", "country"), "yes/no, 1/0"),
        (("missing.csv",), "Can't read that file"),
    ],
)
def test_bad_input_gets_a_plain_message(args, message):
    code, out = cli(*args)
    assert code == 1 and message in out and "Traceback" not in out
