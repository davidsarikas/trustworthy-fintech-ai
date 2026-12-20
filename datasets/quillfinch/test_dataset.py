"""R1 acceptance tests (docs/strategy.md §6), plus proof that every injected pattern in
ground_truth.json is observable in the generated data. Evals rely on these being true."""

import csv
import hashlib
import json
import math
import time
from collections import defaultdict
from datetime import date

import generate as g
import pytest

SEED = 42
# Change only when the generator changes on purpose; say why in the commit message.
GOLDEN_SHA256 = "caf0dfca398aea36d44433b1f1bfb6bff91efcc614fd3be28521276e7c9f0670"


def digest(folder):
    h = hashlib.sha256()
    for p in sorted(folder.iterdir()):
        h.update(p.name.encode())
        h.update(p.read_bytes())
    return h.hexdigest()


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    out = tmp_path_factory.mktemp("seed42")
    t0 = time.perf_counter()
    g.write(out, *g.generate(SEED))
    return out, time.perf_counter() - t0


@pytest.fixture(scope="module")
def d(run):
    out, _ = run
    t = {n: list(csv.DictReader(open(out / f"{n}.csv", encoding="utf-8"))) for n in g.TABLES}
    t["cust"] = {c["customer_id"]: c for c in t["customers"]}
    t["steps"] = defaultdict(set)
    for e in t["onboarding_events"]:
        t["steps"][e["customer_id"]].add(e["step"])
    t["truth"] = json.loads((out / "ground_truth.json").read_text())
    return t


def rate(d, keep, num, den):
    """Share of customers who reached `den` and also reached `num`."""
    cs = [c for c in d["customers"] if keep(c) and den in d["steps"][c["customer_id"]]]
    assert len(cs) > 200, "too few customers for a stable rate"
    return sum(num in d["steps"][c["customer_id"]] for c in cs) / len(cs)


def wk(c):
    return int(c["signup_week"])


def txn_week(t):
    return (date.fromisoformat(t["txn_date"]) - g.START).days // 7


def srm_p(a, b):
    """Chi-square test (1 df) against a 50/50 split."""
    chi2 = (a - b) ** 2 / (a + b)
    return math.erfc(math.sqrt(chi2 / 2))


def arms(d, exp):
    out = {}
    for v in "AB":
        ids = [
            a["customer_id"]
            for a in d["experiment_assignments"]
            if a["experiment_id"] == exp and a["variant"] == v
        ]
        out[v] = (len(ids), sum("first_transfer" in d["steps"][i] for i in ids) / len(ids))
    return out


# --- R1 acceptance criteria ------------------------------------------------------------------


def test_same_seed_is_byte_identical(run, tmp_path):
    g.write(tmp_path, *g.generate(SEED))
    assert digest(tmp_path) == digest(run[0])


def test_matches_golden_checksum(run):
    # Catches unintended changes and cross-platform or cross-version drift in CI.
    assert digest(run[0]) == GOLDEN_SHA256


def test_generates_in_under_10_seconds(run):
    assert run[1] < 10


def test_no_personal_data_columns():
    banned = ("name", "email", "phone", "address", "birth", "iban", "card_number", "ip")
    for table, cols in g.TABLES.items():
        for col in cols:
            assert not any(b in col.split("_") or col.startswith(b) for b in banned), (table, col)


def test_referential_integrity(d):
    cust, partners = d["cust"], {p["partner_id"] for p in d["partners"]}
    txn_ids = {t["txn_id"] for t in d["transactions"]}
    assert all(c["partner_id"] in partners for c in d["customers"] if c["channel"] == "partner")
    for table in ("onboarding_events", "accounts", "transactions", "experiment_assignments"):
        assert all(r["customer_id"] in cust for r in d[table]), table
    assert all(x["txn_id"] in txn_ids and x["customer_id"] in cust for x in d["disputes"])
    end = g.END.isoformat()
    assert all(t["txn_date"] <= end for t in d["transactions"])
    assert all(e["event_date"] <= end for e in d["onboarding_events"])


def test_ground_truth_lists_every_pattern(d):
    assert [p["id"] for p in d["truth"]["patterns"]] == [f"P{i}" for i in range(1, 8)]
    assert d["truth"]["seed"] == SEED


# --- Injected patterns are observable --------------------------------------------------------


def test_p1_kyc_approval_drop_only_in_de_small_business(d):
    def kyc(country, after):
        return rate(
            d,
            lambda c: (
                c["segment"] == "small_business"
                and c["country"] == country
                and (g.P1_WEEK <= wk(c) <= 48 if after else wk(c) < g.P1_WEEK)
            ),
            "kyc_approved",
            "kyc_submitted",
        )

    assert kyc("DE", False) > 0.75 and kyc("DE", True) < 0.50
    assert abs(kyc("GB", False) - kyc("GB", True)) < 0.05  # control is flat


def test_p2_activation_falls_by_mix_not_by_rate(d):
    def act(keep, after):
        return rate(
            d,
            lambda c: keep(c) and (40 <= wk(c) <= 48 if after else 30 <= wk(c) <= 39),
            "first_transfer",
            "signed_up",
        )

    def everyone(c):
        return True

    def social(c):
        return c["channel"] == "paid_social"

    def other(c):
        return c["channel"] != "paid_social"

    assert act(everyone, False) - act(everyone, True) > 0.025  # the headline drop
    assert abs(act(social, False) - act(social, True)) < 0.04  # rates within channels flat
    assert abs(act(other, False) - act(other, True)) < 0.02


def test_p3_partner_p07_destroys_value(d):
    contrib = defaultdict(float)
    for t in d["transactions"]:
        contrib[t["customer_id"]] += sum(
            float(t[k]) for k in ("fx_spread_gbp", "fee_gbp", "interchange_gbp")
        ) - float(t["cost_gbp"])
    ratio = defaultdict(list)
    for c in d["customers"]:
        if c["partner_id"]:
            ratio[c["partner_id"]].append(
                contrib[c["customer_id"]] / float(c["acquisition_cost_gbp"])
            )
    mean = {p: sum(v) / len(v) for p, v in ratio.items()}
    assert mean[g.P3_PARTNER] < 0.2
    assert all(v > 0.8 for p, v in mean.items() if p != g.P3_PARTNER)


def test_p4_pln_transfers_lose_money_after_week_20(d):
    margin = defaultdict(list)
    for t in d["transactions"]:
        if t["type"] == "fx_transfer":
            key = (t["corridor"].endswith("PLN"), txn_week(t) >= g.P4_WEEK)
            margin[key].append(float(t["fx_spread_gbp"]) - float(t["cost_gbp"]))
    avg = {k: sum(v) / len(v) for k, v in margin.items()}
    assert avg[(True, False)] > 0 and avg[(True, True)] < 0
    assert avg[(False, True)] > 0


def test_p5_partner_p04_dispute_spike(d):
    disputed = {x["txn_id"] for x in d["disputes"]}
    n = defaultdict(lambda: [0, 0])
    for t in d["transactions"]:
        if t["type"] == "card_spend":
            k = d["cust"][t["customer_id"]]["partner_id"] == g.P5_PARTNER
            n[k][0] += t["txn_id"] in disputed
            n[k][1] += 1
    assert n[True][0] / n[True][1] > 5 * n[False][0] / n[False][1]


def test_p6_exp01_real_lift_clean_split(d):
    a = arms(d, g.P6_EXP)
    assert srm_p(a["A"][0], a["B"][0]) > 0.01
    assert a["B"][1] - a["A"][1] > 0.03


def test_p7_exp02_sample_ratio_mismatch_and_fake_lift(d):
    a = arms(d, g.P7_EXP)
    assert srm_p(a["A"][0], a["B"][0]) < 0.001
    assert a["B"][1] - a["A"][1] > 0.05  # looks like a win; it is not


def test_a1_last_weeks_are_right_censored(d):
    def act(w):
        return rate(d, lambda c: wk(c) == w, "first_transfer", "signed_up")

    assert act(g.WEEKS - 1) < 0.5 * act(45)
