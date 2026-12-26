import csv
import random
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import pytest
from unit_economics import by_group, columns, economics, heavy_costs, report, sensitivity, table

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "datasets" / "quillfinch" / "out"
SCRIPT = Path(__file__).with_name("unit_economics.py")
EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "partners.csv"
REVENUE = ["fx_spread", "transfer_fees", "card_interchange"]


def cli(*args):
    p = subprocess.run([sys.executable, SCRIPT, *map(str, args)], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


@pytest.fixture(scope="module")
def customers():
    """The export a finance team would have: one row per Quillfinch customer."""
    if not (OUT / "customers.csv").exists():
        gen = ROOT / "datasets" / "quillfinch" / "generate.py"
        subprocess.run([sys.executable, str(gen), "--seed", "42"], check=True)

    def read(name):
        with open(OUT / f"{name}.csv", newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    t = defaultdict(lambda: defaultdict(float))
    names = {"fx_spread_gbp": "fx_spread", "fee_gbp": "transfer_fees"}
    names |= {"interchange_gbp": "card_interchange", "cost_gbp": "transaction_costs"}
    for r in read("transactions"):
        for col, name in names.items():
            t[r["customer_id"]][name] += float(r[col])
    for r in read("disputes"):
        lost = float(r["amount_gbp"]) if r["outcome"] == "lost" else 0
        t[r["customer_id"]]["dispute_losses"] += lost + float(r["chargeback_fee_gbp"])
    cols = [*names.values(), "dispute_losses"]
    return [
        {
            "signup_date": c["signup_date"],
            "channel": c["channel"],
            "partner": c["partner_id"],
            "acquisition_cost": c["acquisition_cost_gbp"],
            **{k: f"{t[c['customer_id']][k]:.2f}" for k in cols},
        }
        for c in read("customers")
    ]


# --- From figures


def test_matches_a_hand_calculation():
    # 10 a month, half lost each month, 3 months: 10 + 5 + 2.5 = 17.5
    e = economics({"ads": 12}, {"fx": 12}, {"processing": 2}, churn=0.5, months=3)
    assert e["value"] == pytest.approx(17.5) and e["net"] == pytest.approx(5.5)
    assert e["payback_month"] == 2  # 10 after month 1, 15 after month 2


def test_matches_a_customer_by_customer_simulation():
    rng, total, n = random.Random(1), 0.0, 40_000
    for _ in range(n):
        if rng.random() < 0.4:
            for _month in range(24):
                total += 5.5
                if rng.random() < 0.08:
                    break
    e = economics({"ads": 20}, {"fx": 7}, {"c": 1.5}, churn=0.08, activation=0.4, months=24)
    assert total / n == pytest.approx(e["value"], rel=0.03)


def test_every_break_even_value_really_breaks_even():
    base = dict(cac={"ads": 28, "kyc": 2}, revenue={"fx": 4, "plan": 3}, cost={"proc": 1.5})
    base |= {"churn": 0.05, "activation": 0.6, "months": 36}
    rows = sensitivity(**base)
    assert {r["input"] for r in rows} == {"ads", "kyc", "fx", "plan", "proc", "churn", "activation"}
    for r in rows:
        k, changed = r["input"], dict(base)
        for group in ("cac", "revenue", "cost"):
            if k in base[group]:
                changed[group] = {**base[group], k: r["limit"]}
        if k in ("churn", "activation"):
            changed[k] = r["limit"]
        if r["limit"] > 0:  # a line that could fall to nothing has no break-even
            assert economics(**changed)["net"] == pytest.approx(0, abs=1e-6), k


@pytest.mark.parametrize(
    ("cac", "revenue", "cost", "churn", "verdict"),
    [
        (20, 10, 2, 0.05, "PAYS BACK in month 3, and still does"),
        (100, 10, 4, 0.05, "PAYS BACK in month 35, BUT FRAGILE"),
        (150, 10, 4, 0.03, "DOESN'T PAY BACK within 36 months. It would later"),
        (150, 10, 4, 0.05, "NEVER PAYS BACK"),
        (10, 3, 4, 0.05, "LOSES MONEY ON EVERY ACTIVE CUSTOMER"),
    ],
)
def test_verdicts(cac, revenue, cost, churn, verdict):
    assert verdict in report({"ads": cac}, {"fx": revenue}, {"proc": cost}, churn)


def test_missing_inputs_give_no_verdict():
    code, text = cli("--cac", "30", "--revenue", "fx=4")
    assert code == 0 and text.startswith("NO VERDICT YET") and "churn" in text and "cost" in text


def test_yearly_churn_is_converted_not_divided_by_12():
    _, text = cli("--cac", 1, "--revenue", "fx=4", "--cost", 1, "--yearly-churn", 0.5)
    assert "- churn: 50.0% a year to" in text
    _, monthly = cli("--cac", 1, "--revenue", "fx=4", "--cost", 1, "--churn", 0.056126)
    assert "- churn: 5.6% a month to" in monthly  # not 50 / 12 = 4.2%
    assert text.split("What matters")[0] == monthly.split("What matters")[0]


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["--churn", 5], "share between 0 and 1"),
        (["--churn", 0.1, "--activation", 0], "--activation is a share"),
        (["--churn", 0.1, "--yearly-churn", 0.5], "not both"),
        (["--churn", 0.1, "--cost", "x=abc"], "needs a number"),
        (["--churn", 0.1, "--cost", "fx=1"], "different name"),
    ],
)
def test_bad_figures_say_what_to_fix(args, message):
    code, text = cli("--cac", "ads=30", "--revenue", "fx=4", "--cost", "c=1", *args)
    assert code == 1 and message in text and "Traceback" not in text


# --- From a CSV


def test_finds_the_planted_bad_partner(customers):
    rows = [r for r in customers if r["partner"]]
    groups, _ = by_group(
        rows, "partner", ["acquisition_cost"], REVENUE, ["transaction_costs"], when="signup_date"
    )
    ratio = {g["group"]: g["ratio"] for g in groups}
    # Data card, pattern P3
    assert groups[0]["group"] == "P07" and ratio.pop("P07") == pytest.approx(0.05, abs=0.005)
    assert min(ratio.values()) == pytest.approx(1.09, abs=0.005)
    assert max(ratio, key=ratio.get) == "P04"  # looks best until disputes are counted (P5)
    groups, _ = by_group(
        rows, "partner", ["acquisition_cost"], REVENUE, ["transaction_costs", "dispute_losses"]
    )
    assert groups[-1]["group"] != "P04"
    notes = heavy_costs(groups)
    assert len(notes) == 1 and "dispute_losses takes" in notes[0] and "from P04" in notes[0]


def test_new_customers_are_flagged_not_condemned(customers):
    text = table(
        customers,
        "channel",
        ["acquisition_cost"],
        REVENUE,
        ["transaction_costs"],
        None,
        "signup_date",
    )
    assert "NOT YET PAID BACK: paid_social" in text
    assert "TOO NEW TO COMPARE: paid_social." in text and "with --before 2025-07-06." in text


def test_before_compares_older_customers_and_keeps_their_true_age(customers):
    args = ("channel", ["acquisition_cost"], REVENUE, ["transaction_costs"], None, "signup_date")
    groups, _ = by_group(customers, *args, before="2025-07-01")
    assert sum(g["count"] for g in groups) == sum(
        c["signup_date"] < "2025-07-01" for c in customers
    )
    # Age runs to the last signup in the whole file (4 Jan 2026), not to the cut-off
    assert all(188 <= g["age_days"] <= 363 for g in groups)
    assert "NOT YET PAID BACK" not in table(customers, *args, "2025-07-01")
    with pytest.raises(ValueError, match="changes nothing. Halfway is 2025-07-06"):
        by_group(customers, *args, before="2026-07-01")


def test_example_file_matches_the_dataset(customers):
    cols = [*REVENUE, "transaction_costs", "dispute_losses"]
    want = {}
    for r in customers:
        if r["partner"]:
            w = want.setdefault(
                r["partner"], dict.fromkeys(["signups", "acquisition_cost", *cols], 0.0)
            )
            w["signups"] += 1
            for c in ("acquisition_cost", *cols):
                w[c] += float(r[c])
    with open(EXAMPLE, newline="", encoding="utf-8") as f:
        got = {r.pop("partner"): {k: float(v) for k, v in r.items()} for r in csv.DictReader(f)}
    assert got == {p: pytest.approx(w, abs=0.01) for p, w in sorted(want.items())}


def test_messy_cells_and_negative_costs():
    rows = [
        {"g": "a", "cac": "£1,000", "rev": "(50)", "fee": "-10"},
        {"g": "a", "cac": "", "rev": "€1500", "fee": "-20"},
    ]
    groups, notes = by_group(rows, "g", ["cac"], ["rev"], ["fee"])
    assert groups[0]["net"] == pytest.approx(1450 - 30 - 1000)
    assert "1 blank cells in 'cac'" in notes[0] and "sign was flipped" in notes[1]


def test_errors_and_column_list_never_show_cell_values(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("email,cac,rev\nsam@example.invalid,secret,2\n", encoding="utf-8")
    for args in ([], ["--cac", "cac", "--revenue", "rev"], ["--cac", "nope", "--revenue", "rev"]):
        _, text = cli(f, *args)
        assert "sam@" not in text and "secret" not in text and "Traceback" not in text
    with f.open(newline="", encoding="utf-8") as h:
        assert "email: text or dates, 1 different" in columns(list(csv.DictReader(h)))


def test_grouping_by_an_id_is_refused():
    rows = [{"id": str(i), "cac": "1", "rev": "2"} for i in range(100)]
    with pytest.raises(ValueError, match="100 different values"):
        by_group(rows, "id", ["cac"], ["rev"], [])
