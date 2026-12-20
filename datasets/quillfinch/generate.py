#!/usr/bin/env python3
"""Generate the Quillfinch synthetic fintech dataset.

Quillfinch is a fictional UK/EU payments and FX app. Stdlib only. The same seed always
produces byte-identical files. Every injected pattern is defined once below, written to
ground_truth.json, and explained in DATA_CARD.md.

    python datasets/quillfinch/generate.py --seed 42 [--out DIR]
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import time
from datetime import date, timedelta
from pathlib import Path

START = date(2025, 1, 6)  # Monday of week 0
WEEKS = 52
END = START + timedelta(weeks=WEEKS, days=-1)  # inclusive: 2026-01-04

# --- Acquisition -----------------------------------------------------------------------------
BASE_SIGNUPS = 420  # per week at week 0
GROWTH = 1.008  # weekly growth in base signups
COUNTRIES = {"GB": 0.45, "DE": 0.20, "FR": 0.15, "ES": 0.10, "IE": 0.10}
CHANNELS = {
    "organic": 0.30,
    "paid_search": 0.20,
    "paid_social": 0.20,
    "partner": 0.20,
    "referral": 0.10,
}
CHANNEL_CAC = {"organic": 0.0, "paid_search": 42.0, "paid_social": 28.0, "referral": 20.0}
# partner_id: (type, cost per signup in GBP)
PARTNERS = {
    "P01": ("travel", 35.0),
    "P02": ("ecommerce", 30.0),
    "P03": ("payroll", 60.0),
    "P04": ("affiliate", 25.0),
    "P05": ("travel", 40.0),
    "P06": ("accounting_software", 70.0),
    "P07": ("comparison_site", 95.0),
    "P08": ("ecommerce", 30.0),
}
SMB_SHARE = 0.28
SMB_SHARE_B2B_PARTNER = 0.65  # payroll and accounting_software partners
PREMIUM_SHARE = 0.15  # consumers on the premium plan
MONTHLY_FEE = {"standard": 0.0, "premium": 7.0, "business": 12.0}

# --- Onboarding funnel -----------------------------------------------------------------------
P_SUBMIT = {
    "organic": 0.85,
    "paid_search": 0.80,
    "paid_social": 0.62,
    "partner": 0.80,
    "referral": 0.88,
}
P_APPROVE = {"consumer": 0.90, "small_business": 0.82}
P_DEPOSIT = {
    "organic": 0.82,
    "paid_search": 0.78,
    "paid_social": 0.60,
    "partner": 0.76,
    "referral": 0.85,
}
P_TRANSFER = {"consumer": 0.80, "small_business": 0.88}

# --- Activity and money ----------------------------------------------------------------------
TXNS_PER_WEEK = {"consumer": 0.9, "small_business": 2.0}
CHURN_PER_WEEK = {"consumer": 0.012, "small_business": 0.008}
P_FX = {"consumer": 0.40, "small_business": 0.65}  # otherwise card spend
FX_AMOUNT = {"consumer": (math.log(350), 0.9), "small_business": (math.log(2500), 1.0)}
CARD_AMOUNT = {"consumer": (math.log(30), 0.8), "small_business": (math.log(110), 0.9)}
CORRIDORS = {
    "GBP": {"EUR": 0.50, "USD": 0.25, "PLN": 0.15, "INR": 0.10},
    "EUR": {"GBP": 0.35, "USD": 0.35, "PLN": 0.20, "CHF": 0.10},
}
SPREAD_PCT = {"EUR": 0.40, "GBP": 0.40, "USD": 0.50, "PLN": 0.60, "INR": 0.80, "CHF": 0.50}
FX_COST_PCT = {"EUR": 0.12, "GBP": 0.12, "USD": 0.15, "PLN": 0.35, "INR": 0.45, "CHF": 0.15}
FX_FIXED_COST = 0.20
TRANSFER_FEE = {"standard": 0.60, "premium": 0.0, "business": 1.50}
INTERCHANGE_PCT = {"consumer": 0.20, "small_business": 1.20}
CARD_COST_PCT, CARD_FIXED_COST = 0.08, 0.02
DISPUTE_RATE = 0.002  # per card transaction
DISPUTE_REASONS = {"fraud": 0.40, "not_received": 0.35, "duplicate": 0.25}
DISPUTE_LOST = 0.55
CHARGEBACK_FEE = 15.0
BALANCE = {"consumer": (math.log(900), 1.0), "small_business": (math.log(12000), 1.1)}

# --- Injected patterns (ground truth for evals; see DATA_CARD.md) ----------------------------
P1_WEEK, P1_APPROVE = 30, 0.40  # KYC approval for small businesses in DE collapses
P2_WEEK, P2_EXTRA = 40, 0.60  # extra paid_social signups, as a share of base volume
P3_PARTNER, P3_ACTIVITY, P3_CHURN = "P07", 0.25, 0.05  # costly partner, low-value customers
P4_WEEK, P4_SPREAD_PCT = 20, 0.10  # PLN spread misconfigured below its cost
P5_PARTNER, P5_DISPUTE_RATE, P5_LOST = "P04", 0.03, 0.90  # fraud via one affiliate
P6_EXP, P6_WEEKS, P6_DEPOSIT_LIFT = "EXP-01", (12, 17), 0.15  # real effect, ~+8pp activation
P7_EXP, P7_WEEKS = "EXP-02", (22, 27)  # no effect; B logged only after KYC submit -> SRM

GROUND_TRUTH = [
    {
        "id": "P1",
        "kind": "rate_change",
        "summary": "KYC approval rate for small businesses in DE falls from week 30.",
        "metric": "kyc_approved / kyc_submitted",
        "where": {"segment": "small_business", "country": "DE", "signup_week": f">={P1_WEEK}"},
        "injected": {"before": P_APPROVE["small_business"], "after": P1_APPROVE},
        "unaffected": "Every other segment and country combination.",
    },
    {
        "id": "P2",
        "kind": "mix_shift",
        "summary": "Extra low-intent paid_social signups from week 40 pull the overall "
        "activation rate down while signups rise. Rates within each channel do not change.",
        "metric": "first_transfer / signed_up",
        "where": {"channel": "paid_social", "signup_week": f">={P2_WEEK}"},
        "injected": {"extra_paid_social_signups_share_of_base": P2_EXTRA},
        "trap": "This is a mix shift, not a rate change: per-channel activation is flat.",
    },
    {
        "id": "P3",
        "kind": "negative_unit_economics",
        "summary": "Partner P07 has the highest cost per signup but its customers transact "
        "rarely and churn fast, so its contribution per signup is far below every other partner.",
        "where": {"partner_id": P3_PARTNER},
        "injected": {
            "cost_per_signup_gbp": PARTNERS[P3_PARTNER][1],
            "activity_multiplier": P3_ACTIVITY,
            "weekly_churn": P3_CHURN,
        },
    },
    {
        "id": "P4",
        "kind": "pricing_leak",
        "summary": "From week 20 the FX spread on PLN corridors is 0.10%, below the 0.35% "
        "liquidity cost, so every PLN transfer loses money before the fixed fee.",
        "where": {"corridor": ["GBP-PLN", "EUR-PLN"], "txn_week": f">={P4_WEEK}"},
        "injected": {
            "spread_pct_before": SPREAD_PCT["PLN"],
            "spread_pct_after": P4_SPREAD_PCT,
            "cost_pct": FX_COST_PCT["PLN"],
        },
    },
    {
        "id": "P5",
        "kind": "risk_concentration",
        "summary": "Card disputes from partner P04 customers run at about 15x the baseline "
        "rate, mostly fraud, and are mostly lost.",
        "where": {"partner_id": P5_PARTNER, "type": "card_spend"},
        "injected": {
            "dispute_rate": P5_DISPUTE_RATE,
            "baseline_rate": DISPUTE_RATE,
            "lost_share": P5_LOST,
        },
    },
    {
        "id": "P6",
        "kind": "experiment_true_effect",
        "summary": "EXP-01 variant B raises first-deposit probability by 15pp, which lifts "
        "activation. The split is clean.",
        "where": {"experiment_id": P6_EXP},
        "injected": {"first_deposit_lift_abs": P6_DEPOSIT_LIFT, "designed_split": "50/50"},
    },
    {
        "id": "P7",
        "kind": "experiment_srm",
        "summary": "EXP-02 has no true effect. A logging bug records variant-B assignments only "
        "once the user submits KYC, so B loses its early drop-offs: a sample ratio mismatch "
        "and a fake lift for B.",
        "where": {"experiment_id": P7_EXP},
        "injected": {"true_effect": 0, "b_logged_only_after": "kyc_submitted"},
        "trap": "The right call is 'invalid test, do not ship B', not 'B wins'.",
    },
]
ARTEFACTS = [
    {
        "id": "A1",
        "kind": "right_censoring",
        "summary": "Funnel steps after 2026-01-04 are not observed, so signup cohorts from the "
        "last ~3 weeks look worse than they are. Not a real drop.",
    }
]

TABLES = {
    "partners": ["partner_id", "type", "cost_per_signup_gbp"],
    "customers": [
        "customer_id",
        "signup_date",
        "signup_week",
        "segment",
        "country",
        "channel",
        "partner_id",
        "plan",
        "monthly_fee_gbp",
        "acquisition_cost_gbp",
        "churned_date",
    ],
    "onboarding_events": ["customer_id", "step", "event_date"],
    "accounts": ["account_id", "customer_id", "currency", "opened_date", "avg_balance_gbp"],
    "transactions": [
        "txn_id",
        "customer_id",
        "txn_date",
        "type",
        "corridor",
        "amount_gbp",
        "fx_spread_gbp",
        "fee_gbp",
        "interchange_gbp",
        "cost_gbp",
    ],
    "disputes": [
        "dispute_id",
        "txn_id",
        "customer_id",
        "opened_date",
        "reason",
        "amount_gbp",
        "outcome",
        "chargeback_fee_gbp",
    ],
    "experiments": [
        "experiment_id",
        "title",
        "start_date",
        "end_date",
        "designed_split",
        "primary_metric",
    ],
    "experiment_assignments": ["experiment_id", "customer_id", "variant", "assigned_date"],
}


def week_of(d: date) -> int:
    return (d - START).days // 7


def money(x: float) -> str:
    return f"{x:.2f}"


def pick(rng: random.Random, weights: dict[str, float]) -> str:
    return rng.choices(list(weights), list(weights.values()))[0]


def poisson(rng: random.Random, lam: float) -> int:
    # Knuth's method: fine for the small rates used here.
    limit, k, p = math.exp(-lam), 0, rng.random()
    while p > limit:
        k += 1
        p *= rng.random()
    return k


def _funnel(rng, c, signup, exp, variant):
    seg, ch = c["segment"], c["channel"]
    p_approve = P_APPROVE[seg]
    if seg == "small_business" and c["country"] == "DE" and c["signup_week"] >= P1_WEEK:
        p_approve = P1_APPROVE
    lift = P6_DEPOSIT_LIFT if (exp, variant) == (P6_EXP, "B") else 0.0
    steps = [
        ("kyc_submitted", P_SUBMIT[ch], (0, 2)),
        ("kyc_approved", p_approve, (1, 5) if seg == "small_business" else (0, 3)),
        ("first_deposit", P_DEPOSIT[ch] + lift, (0, 6)),
        ("first_transfer", P_TRANSFER[seg], (0, 6)),
    ]
    events, d = [("signed_up", signup)], signup
    for step, p, (lo, hi) in steps:
        if rng.random() >= p:
            break
        d += timedelta(days=rng.randint(lo, hi))
        if d > END:
            break  # right-censored (artefact A1)
        events.append((step, d))
    return events


def _txn(rng, c, d):
    seg, plan = c["segment"], c["plan"]
    if rng.random() < P_FX[seg]:
        home = "GBP" if c["country"] == "GB" else "EUR"
        dest = pick(rng, CORRIDORS[home])
        amount = min(rng.lognormvariate(*FX_AMOUNT[seg]), 50_000.0)
        spread = SPREAD_PCT[dest]
        if dest == "PLN" and week_of(d) >= P4_WEEK:
            spread = P4_SPREAD_PCT
        cost = amount * FX_COST_PCT[dest] / 100 + FX_FIXED_COST
        return [
            "fx_transfer",
            f"{home}-{dest}",
            amount,
            amount * spread / 100,
            TRANSFER_FEE[plan],
            0.0,
            cost,
        ]
    amount = min(rng.lognormvariate(*CARD_AMOUNT[seg]), 5_000.0)
    cost = amount * CARD_COST_PCT / 100 + CARD_FIXED_COST
    return ["card_spend", "", amount, 0.0, 0.0, amount * INTERCHANGE_PCT[seg] / 100, cost]


def _activity(rng, c, activated):
    seg, p3 = c["segment"], c["partner_id"] == P3_PARTNER
    lam = (
        TXNS_PER_WEEK[seg] * (P3_ACTIVITY if p3 else 1.0) * (1.5 if c["plan"] == "premium" else 1.0)
    )
    hazard = P3_CHURN if p3 else CHURN_PER_WEEK[seg]
    txns, wk = [], activated
    while wk <= END:
        if rng.random() < hazard:
            return txns, wk
        for _ in range(poisson(rng, lam)):
            d = wk + timedelta(days=rng.randrange(7))
            if d <= END:
                txns.append([c["customer_id"], d, *_txn(rng, c, d)])
        wk += timedelta(weeks=1)
    return txns, None


def generate(seed: int = 42) -> tuple[dict[str, list[list]], dict]:
    """Return ({table: rows}, ground_truth). Rows hold display-ready strings and numbers."""
    rng_c = random.Random(f"quillfinch:{seed}:customers")
    rng_t = random.Random(f"quillfinch:{seed}:activity")
    rng_d = random.Random(f"quillfinch:{seed}:disputes")
    out = {name: [] for name in TABLES}
    out["partners"] = [[pid, t, money(cpa)] for pid, (t, cpa) in PARTNERS.items()]
    txns, partner_of, n_acc = [], {}, 0

    for w in range(WEEKS):
        volume = BASE_SIGNUPS * GROWTH**w
        channels = [pick(rng_c, CHANNELS) for _ in range(round(volume * rng_c.gauss(1, 0.05)))]
        if w >= P2_WEEK:
            channels += ["paid_social"] * round(volume * P2_EXTRA)
        for ch in channels:
            cid = f"C{len(out['customers']) + 1:06d}"
            pid = rng_c.choice(list(PARTNERS)) if ch == "partner" else ""
            b2b = pid and PARTNERS[pid][0] in ("payroll", "accounting_software")
            smb = rng_c.random() < (SMB_SHARE_B2B_PARTNER if b2b else SMB_SHARE)
            seg = "small_business" if smb else "consumer"
            plan = (
                "business" if smb else ("premium" if rng_c.random() < PREMIUM_SHARE else "standard")
            )
            signup = START + timedelta(weeks=w, days=rng_c.randrange(7))
            c = {
                "customer_id": cid,
                "segment": seg,
                "country": pick(rng_c, COUNTRIES),
                "channel": ch,
                "partner_id": pid,
                "plan": plan,
                "signup_week": w,
            }
            partner_of[cid] = pid

            exp = P6_EXP if P6_WEEKS[0] <= w <= P6_WEEKS[1] else ""
            exp = P7_EXP if P7_WEEKS[0] <= w <= P7_WEEKS[1] else exp
            variant = ("A" if rng_c.random() < 0.5 else "B") if exp else ""
            events = _funnel(rng_c, c, signup, exp, variant)
            steps = dict(events)
            if exp:
                dropped = exp == P7_EXP and variant == "B" and "kyc_submitted" not in steps
                if not dropped:
                    out["experiment_assignments"].append([exp, cid, variant, signup])
            out["onboarding_events"] += [[cid, s, d] for s, d in events]

            if "kyc_approved" in steps:
                home = "GBP" if c["country"] == "GB" else "EUR"
                funded = "first_deposit" in steps
                accounts = [(home, 1.0)]
                if "first_transfer" in steps and rng_t.random() < 0.3:
                    accounts.append(
                        (
                            "USD" if rng_t.random() < 0.5 else ("EUR" if home == "GBP" else "GBP"),
                            0.3,
                        )
                    )
                for cur, scale in accounts:
                    n_acc += 1
                    bal = rng_t.lognormvariate(*BALANCE[seg]) * scale if funded else 0.0
                    out["accounts"].append(
                        [f"A{n_acc:06d}", cid, cur, steps["kyc_approved"], money(bal)]
                    )

            churned = None
            if "first_transfer" in steps:
                customer_txns, churned = _activity(rng_t, c, steps["first_transfer"])
                txns += customer_txns
            cac = PARTNERS[pid][1] if pid else CHANNEL_CAC[ch]
            out["customers"].append(
                [
                    cid,
                    signup,
                    w,
                    seg,
                    c["country"],
                    ch,
                    pid,
                    plan,
                    money(MONTHLY_FEE[plan]),
                    money(cac),
                    churned or "",
                ]
            )

    txns.sort(key=lambda t: (t[1], t[0]))  # by date, then customer; stable
    for i, (cid, d, kind, corridor, amount, fx, fee, ic, cost) in enumerate(txns, 1):
        tid = f"T{i:07d}"
        out["transactions"].append(
            [
                tid,
                cid,
                d,
                kind,
                corridor,
                money(amount),
                money(fx),
                money(fee),
                money(ic),
                money(cost),
            ]
        )
        if kind != "card_spend":
            continue
        p5 = partner_of[cid] == P5_PARTNER
        if rng_d.random() < (P5_DISPUTE_RATE if p5 else DISPUTE_RATE):
            opened = d + timedelta(days=rng_d.randint(3, 45))
            reason = "fraud" if p5 and rng_d.random() < 0.9 else pick(rng_d, DISPUTE_REASONS)
            lost = rng_d.random() < (P5_LOST if p5 else DISPUTE_LOST)
            if opened <= END:
                out["disputes"].append(
                    [
                        f"D{len(out['disputes']) + 1:05d}",
                        tid,
                        cid,
                        opened,
                        reason,
                        money(amount),
                        "lost" if lost else "won",
                        money(CHARGEBACK_FEE),
                    ]
                )

    def window(weeks):
        return START + timedelta(weeks=weeks[0]), START + timedelta(weeks=weeks[1] + 1, days=-1)

    metric = "first_transfer within 28 days of signup"
    out["experiments"] = [
        [P6_EXP, "Onboarding checklist", *window(P6_WEEKS), "50/50", metric],
        [P7_EXP, "Redesigned pricing page", *window(P7_WEEKS), "50/50", metric],
    ]
    truth = {
        "dataset": "quillfinch",
        "seed": seed,
        "period": {"start": START.isoformat(), "end": END.isoformat(), "weeks": WEEKS},
        "patterns": GROUND_TRUTH,
        "artefacts": ARTEFACTS,
    }
    return out, truth


def write(out_dir: Path, tables: dict[str, list[list]], truth: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with open(out_dir / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(TABLES[name])
            w.writerows([v.isoformat() if isinstance(v, date) else v for v in r] for r in rows)
    (out_dir / "ground_truth.json").write_text(json.dumps(truth, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
    args = ap.parse_args()
    t0 = time.perf_counter()
    tables, truth = generate(args.seed)
    write(args.out, tables, truth)
    for name, rows in tables.items():
        print(f"{name:<24}{len(rows):>9,} rows")
    print(f"Wrote {args.out} in {time.perf_counter() - t0:.1f}s (seed {args.seed})")


if __name__ == "__main__":
    main()
