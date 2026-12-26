#!/usr/bin/env python3
"""Read-only MCP server over the Quillfinch synthetic dataset (R2).

Five tools: describe_dataset, query_metric, funnel, decompose_change and unit_economics. Agents
should take every number they quote from these tools. The dataset's injected patterns are never
exposed here: they're the exam answers that evals check against.

    python mcp/fintech-data/server.py                  # stdio transport
    QUILLFINCH_DATA=/path/to/out python mcp/...        # another generated copy
"""

from __future__ import annotations

import csv
import os
import sqlite3
import sys
import threading
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

ROOT = Path(__file__).resolve().parents[2]
# One implementation per calculation: each lives with the skill that teaches it.
for _skill in ("growth-diagnosis", "unit-economics-review"):
    sys.path.insert(0, str(ROOT / "skills" / _skill / "scripts"))
from mix_rate import decompose  # noqa: E402
from unit_economics import by_group, heavy_costs, too_new  # noqa: E402

DATA_DIR = Path(os.environ.get("QUILLFINCH_DATA", ROOT / "datasets" / "quillfinch" / "out"))
WEEK0, LAST_WEEK = "2025-01-06", 51
MAX_ROWS = 200

COHORT, TXN = "cust", "txn"  # base tables built in _load()
WEEK_BASIS = {COHORT: "signup cohort week", TXN: "transaction week"}

# name: (base, value SQL, unit, definition, denominator SQL for n, extra WHERE)
METRICS: dict[str, tuple[str, str, str, str, str, str]] = {
    "signups": (COHORT, "COUNT(*)", "count", "Customers who signed up.", "COUNT(*)", ""),
    "kyc_submit_rate": (
        COHORT,
        "AVG(submitted)",
        "rate",
        "kyc_submitted / signups.",
        "COUNT(*)",
        "",
    ),
    "kyc_approval_rate": (
        COHORT,
        "1.0 * SUM(approved) / NULLIF(SUM(submitted), 0)",
        "rate",
        "kyc_approved / kyc_submitted.",
        "SUM(submitted)",
        "",
    ),
    "deposit_rate": (
        COHORT,
        "1.0 * SUM(deposited) / NULLIF(SUM(approved), 0)",
        "rate",
        "first_deposit / kyc_approved.",
        "SUM(approved)",
        "",
    ),
    "first_transfer_rate": (
        COHORT,
        "1.0 * SUM(activated) / NULLIF(SUM(deposited), 0)",
        "rate",
        "first_transfer / first_deposit.",
        "SUM(deposited)",
        "",
    ),
    "activation_rate": (
        COHORT,
        "AVG(activated)",
        "rate",
        "first_transfer / signups (activated = made a first transfer).",
        "COUNT(*)",
        "",
    ),
    "activations": (
        COHORT,
        "SUM(activated)",
        "count",
        "Customers who made a first transfer.",
        "COUNT(*)",
        "",
    ),
    "acquisition_cost_gbp": (
        COHORT,
        "SUM(cac)",
        "gbp",
        "Total acquisition cost (cost per signup, by channel or partner).",
        "COUNT(*)",
        "",
    ),
    "cost_per_signup_gbp": (
        COHORT,
        "AVG(cac)",
        "gbp",
        "Mean acquisition cost per signup.",
        "COUNT(*)",
        "",
    ),
    "contribution_per_signup_gbp": (
        COHORT,
        "AVG(contribution)",
        "gbp",
        "Lifetime-to-date transaction contribution per signup "
        "(excludes plan fees, float, disputes and acquisition "
        "cost).",
        "COUNT(*)",
        "",
    ),
    "contribution_to_acquisition_cost": (
        COHORT,
        "SUM(contribution) / NULLIF(SUM(cac), 0)",
        "ratio",
        "Total transaction contribution / total acquisition cost. Below 1 = not yet paid back.",
        "COUNT(*)",
        "",
    ),
    "transactions": (TXN, "COUNT(*)", "count", "Number of transactions.", "COUNT(*)", ""),
    "volume_gbp": (TXN, "SUM(amount)", "gbp", "Transaction volume.", "COUNT(*)", ""),
    "revenue_gbp": (TXN, "SUM(revenue)", "gbp", "FX spread + fees + interchange.", "COUNT(*)", ""),
    "cost_gbp": (
        TXN,
        "SUM(cost)",
        "gbp",
        "Liquidity, processing and scheme costs.",
        "COUNT(*)",
        "",
    ),
    "contribution_gbp": (TXN, "SUM(revenue - cost)", "gbp", "Revenue minus cost.", "COUNT(*)", ""),
    "contribution_per_transaction_gbp": (
        TXN,
        "AVG(revenue - cost)",
        "gbp",
        "Mean revenue minus cost per transaction.",
        "COUNT(*)",
        "",
    ),
    "dispute_rate": (
        TXN,
        "AVG(disputed)",
        "rate",
        "Disputed card transactions / card transactions.",
        "COUNT(*)",
        "type = 'card_spend'",
    ),
    "dispute_cost_gbp": (
        TXN,
        "SUM(dispute_cost)",
        "gbp",
        "Lost dispute amounts plus chargeback fees (fees apply whether won or lost).",
        "COUNT(*)",
        "",
    ),
}
CUSTOMER_DIMS = ("segment", "country", "channel", "partner_id", "plan")
DIMS = {COHORT: CUSTOMER_DIMS, TXN: (*CUSTOMER_DIMS, "type", "corridor")}
DECIMALS = {"rate": 4, "ratio": 4, "gbp": 2, "count": 0}

_lock = threading.Lock()
_con: sqlite3.Connection | None = None
_values: dict[str, list[str]] = {}

BUILD = f"""
CREATE TABLE steps AS SELECT customer_id,
  MAX(step = 'kyc_submitted') AS submitted, MAX(step = 'kyc_approved') AS approved,
  MAX(step = 'first_deposit') AS deposited, MAX(step = 'first_transfer') AS activated
  FROM onboarding_events GROUP BY customer_id;
CREATE TABLE contrib AS SELECT customer_id,
  SUM(fx_spread_gbp + fee_gbp + interchange_gbp - cost_gbp) AS contribution,
  SUM(fx_spread_gbp + fee_gbp + interchange_gbp) AS revenue, SUM(cost_gbp) AS cost
  FROM transactions GROUP BY customer_id;
CREATE TABLE lost AS SELECT customer_id,
  SUM((outcome = 'lost') * amount_gbp + chargeback_fee_gbp) AS dispute_cost
  FROM disputes GROUP BY customer_id;
CREATE TABLE cust AS SELECT c.customer_id, c.signup_week AS week, c.segment, c.country,
  c.channel, CASE c.partner_id WHEN '' THEN 'none' ELSE c.partner_id END AS partner_id, c.plan,
  c.acquisition_cost_gbp AS cac, s.submitted, s.approved, s.deposited, s.activated,
  COALESCE(k.contribution, 0) AS contribution, c.signup_date,
  COALESCE(k.revenue, 0) AS revenue, COALESCE(k.cost, 0) AS cost,
  COALESCE(l.dispute_cost, 0) AS dispute_cost
  FROM customers c JOIN steps s USING (customer_id) LEFT JOIN contrib k USING (customer_id)
  LEFT JOIN lost l USING (customer_id);
CREATE TABLE txn AS SELECT
  CAST((julianday(t.txn_date) - julianday('{WEEK0}')) / 7 AS INTEGER) AS week, t.type,
  CASE t.corridor WHEN '' THEN 'none' ELSE t.corridor END AS corridor,
  t.amount_gbp AS amount, t.fx_spread_gbp + t.fee_gbp + t.interchange_gbp AS revenue,
  t.cost_gbp AS cost, d.dispute_id IS NOT NULL AS disputed,
  COALESCE((d.outcome = 'lost') * d.amount_gbp + d.chargeback_fee_gbp, 0) AS dispute_cost,
  c.segment, c.country, c.channel, c.partner_id, c.plan
  FROM transactions t JOIN cust c USING (customer_id) LEFT JOIN disputes d USING (txn_id);
"""


def _load() -> sqlite3.Connection:
    global _con
    if _con is None:
        if not (DATA_DIR / "customers.csv").exists():
            raise ToolError(
                f"No dataset at {DATA_DIR}. Run: python datasets/quillfinch/generate.py --seed 42"
            )
        con = sqlite3.connect(":memory:", check_same_thread=False)
        for table in ("customers", "onboarding_events", "transactions", "disputes"):
            with open(DATA_DIR / f"{table}.csv", newline="", encoding="utf-8") as f:
                rows = csv.reader(f)
                cols = next(rows)
                kinds = [
                    "REAL" if c.endswith("_gbp") else "INTEGER" if c == "signup_week" else "TEXT"
                    for c in cols
                ]
                decl = ", ".join(f"{c} {k}" for c, k in zip(cols, kinds, strict=True))
                con.execute(f"CREATE TABLE {table} ({decl})")
                con.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(cols))})", rows)
        con.executescript(BUILD)
        for dim in DIMS[TXN]:
            table = TXN if dim in ("type", "corridor") else COHORT
            q = f"SELECT DISTINCT {dim} FROM {table} ORDER BY 1"
            _values[dim] = [r[0] for r in con.execute(q)]
        _con = con
    return _con


def _query(sql: str, params: list) -> list[dict]:
    with _lock:
        cur = _load().execute(sql, params)
        names = [d[0] for d in cur.description]
        return [dict(zip(names, r, strict=True)) for r in cur.fetchall()]


def _weeks(weeks: list[int] | None, name: str) -> list[int] | None:
    if weeks is None:
        return None
    if len(weeks) != 2 or not 0 <= weeks[0] <= weeks[1] <= LAST_WEEK:
        raise ToolError(f"{name} must be [first, last] with 0 <= first <= last <= {LAST_WEEK}.")
    return list(weeks)


def _where(name, base, filters) -> tuple[list[str], list]:
    """Validated filters as SQL conditions and their parameters."""
    _load()  # validation needs the dimension values
    where, params = [], []
    for dim, values in (filters or {}).items():
        if dim not in DIMS[base]:
            raise ToolError(f"Can't filter {name} by {dim!r}. Allowed: {', '.join(DIMS[base])}.")
        values = [values] if isinstance(values, str) else list(values)
        bad = sorted(set(values) - set(_values[dim]))
        if not values or bad:
            raise ToolError(f"Unknown {dim} value(s) {bad}. Allowed: {', '.join(_values[dim])}.")
        where.append(f"{dim} IN ({','.join('?' * len(values))})")
        params += values
    return where, params


def _run(metric, group_by, filters, weeks) -> list[dict]:
    base, expr, unit, _, denom, extra = METRICS[metric]
    where, params = _where(metric, base, filters)
    if extra:
        where.append(extra)
    if weeks:
        where.append("week BETWEEN ? AND ?")
        params += weeks
    keys = ", ".join(group_by)
    sql = (
        f"SELECT {keys + ', ' if keys else ''}{expr} AS value, {denom} AS n FROM {base}"
        + (f" WHERE {' AND '.join(where)}" if where else "")
        + (f" GROUP BY {keys} ORDER BY {keys}" if keys else "")
        + f" LIMIT {MAX_ROWS + 1}"
    )
    rows = _query(sql, params)
    if len(rows) > MAX_ROWS:
        raise ToolError(f"More than {MAX_ROWS} rows. Add filters or group by fewer dimensions.")
    for r in rows:
        r["value"] = _round(r["value"], unit)
    return rows


def _round(x, unit):
    if x is None:
        return None
    return int(round(x)) if DECIMALS[unit] == 0 else round(x, DECIMALS[unit])


mcp = MCPServer(
    "quillfinch-data",
    instructions=(
        "Read-only data for Quillfinch, a FICTIONAL UK/EU payments and FX app (synthetic data). "
        "Call describe_dataset first. Quote numbers exactly as these tools return them, and "
        "use baseline_weeks for before/after changes instead of doing arithmetic yourself."
    ),
)
READ_ONLY = ToolAnnotations(read_only_hint=True, open_world_hint=False, idempotent_hint=True)


@mcp.tool(annotations=READ_ONLY)
def describe_dataset() -> dict[str, Any]:
    """Describe the dataset: period, week numbering, metrics and dimension values."""
    _load()
    return {
        "company": "Quillfinch (fictional): UK/EU multi-currency accounts, FX transfers and "
        "debit cards for consumers and small businesses. All data is synthetic.",
        "period": {"first_day": WEEK0, "last_day": "2026-01-04", "weeks": f"0-{LAST_WEEK}"},
        "week_numbering": f"Week n starts on {WEEK0} + 7n days.",
        "metrics": {
            name: {"unit": unit, "definition": d, "week_basis": WEEK_BASIS[base]}
            for name, (base, _, unit, d, _, _) in METRICS.items()
        },
        "dimensions": {
            dim: {
                "values": _values[dim],
                "for": "all metrics" if dim in CUSTOMER_DIMS else "transaction metrics only",
            }
            for dim in DIMS[TXN]
        },
        "limits": f"group_by: up to 2 dimensions, or 'week' plus 1 dimension. Max {MAX_ROWS} rows.",
    }


@mcp.tool(annotations=READ_ONLY)
def query_metric(
    metric: str,
    group_by: list[str] | None = None,
    filters: dict[str, list[str]] | None = None,
    weeks: list[int] | None = None,
    baseline_weeks: list[int] | None = None,
) -> dict[str, Any]:
    """Compute one metric, optionally grouped, filtered and compared with a baseline.

    group_by: dimensions (see describe_dataset) and/or "week".
    filters: {dimension: [values]}.
    weeks / baseline_weeks: [first, last], inclusive. With baseline_weeks, each row also has
    baseline_value, change (value - baseline_value) and relative_change (change / baseline).
    n is the denominator size (e.g. customers who submitted KYC for kyc_approval_rate).
    """
    if metric not in METRICS:
        raise ToolError(f"Unknown metric {metric!r}. Allowed: {', '.join(METRICS)}.")
    base, _, unit, definition, _, _ = METRICS[metric]
    group_by = list(group_by or [])
    dims = [g for g in group_by if g != "week"]
    if len(group_by) != len(set(group_by)) or len(group_by) > 2:
        raise ToolError("group_by takes up to 2 distinct entries.")
    for g in dims:
        if g not in DIMS[base]:
            raise ToolError(
                f"Can't group {metric} by {g!r}. Allowed: week, {', '.join(DIMS[base])}."
            )
    weeks, baseline = _weeks(weeks, "weeks"), _weeks(baseline_weeks, "baseline_weeks")
    if baseline and "week" in group_by:
        raise ToolError("Use either group_by week or baseline_weeks, not both.")
    rows = _run(metric, group_by, filters, weeks)
    if baseline:
        before = {tuple(r[g] for g in dims): r for r in _run(metric, dims, filters, baseline)}
        for r in rows:
            b = before.pop(tuple(r[g] for g in dims), {})
            r["baseline_value"], r["baseline_n"] = b.get("value"), b.get("n")
            ok = r["value"] is not None and r["baseline_value"] not in (None, 0)
            r["change"] = _round(r["value"] - r["baseline_value"], unit) if ok else None
            r["relative_change"] = round(r["change"] / r["baseline_value"], 4) if ok else None
    return {
        "metric": metric,
        "unit": unit,
        "definition": definition,
        "week_basis": WEEK_BASIS[base],
        "weeks": weeks or [0, LAST_WEEK],
        "baseline_weeks": baseline,
        "filters": filters or {},
        "group_by": group_by,
        "rows": rows,
    }


@mcp.tool(annotations=READ_ONLY)
def funnel(
    filters: dict[str, list[str]] | None = None, weeks: list[int] | None = None
) -> dict[str, Any]:
    """Onboarding funnel for signup cohorts: customers at each step and conversion rates."""
    weeks = _weeks(weeks, "weeks")
    rows = _run("signups", [], filters, weeks)  # validates filters
    n = rows[0]["n"] if rows else 0
    where, params = [], []
    for dim, values in (filters or {}).items():
        values = [values] if isinstance(values, str) else list(values)
        where.append(f"{dim} IN ({','.join('?' * len(values))})")
        params += values
    if weeks:
        where.append("week BETWEEN ? AND ?")
        params += weeks
    sql = "SELECT SUM(submitted) s, SUM(approved) a, SUM(deposited) d, SUM(activated) t FROM cust"
    got = _query(sql + (f" WHERE {' AND '.join(where)}" if where else ""), params)[0]
    counts = [
        ("signed_up", n),
        ("kyc_submitted", got["s"] or 0),
        ("kyc_approved", got["a"] or 0),
        ("first_deposit", got["d"] or 0),
        ("first_transfer", got["t"] or 0),
    ]
    steps, prev = [], n
    for step, c in counts:
        steps.append(
            {
                "step": step,
                "customers": c,
                "conversion_from_previous": round(c / prev, 4) if prev else None,
                "conversion_from_signup": round(c / n, 4) if n else None,
            }
        )
        prev = c
    return {
        "week_basis": WEEK_BASIS[COHORT],
        "weeks": weeks or [0, LAST_WEEK],
        "filters": filters or {},
        "steps": steps,
    }


@mcp.tool(annotations=READ_ONLY)
def decompose_change(
    metric: str,
    dimension: str,
    weeks: list[int],
    baseline_weeks: list[int],
    filters: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    """Split the change in a rate metric into mix, rate and interaction effects by segment.

    mix_effect: change from segments' shares shifting (rates held at baseline).
    rate_effect: change from segments' own rates moving (shares held at baseline).
    mix_effect + rate_effect + interaction_effect = change. Rate metrics only.
    """
    if metric not in METRICS or METRICS[metric][2] != "rate":
        rates = [m for m, v in METRICS.items() if v[2] == "rate"]
        raise ToolError(f"decompose_change needs a rate metric: {', '.join(rates)}.")
    if dimension == "week":
        raise ToolError("Decompose by a segment dimension, not week.")
    weeks, baseline = _weeks(weeks, "weeks"), _weeks(baseline_weeks, "baseline_weeks")
    out = {}
    for name, period in (("current", weeks), ("baseline", baseline)):
        res = query_metric(metric, group_by=[dimension], filters=filters, weeks=period)
        out[name] = {r[dimension]: (r["n"], r["value"] or 0.0) for r in res["rows"] if r["n"]}
    if not out["current"] or not out["baseline"]:
        raise ToolError("No data in one of the periods for these filters.")
    d = decompose(out["baseline"], out["current"])
    r4 = lambda x: round(x, 4)  # noqa: E731
    return {
        "metric": metric,
        "dimension": dimension,
        "weeks": weeks,
        "baseline_weeks": baseline,
        "filters": filters or {},
        **{
            k: r4(d[k])
            for k in (
                "baseline_rate",
                "rate",
                "change",
                "mix_effect",
                "rate_effect",
                "interaction_effect",
            )
        },
        "segments": [
            {k: v if k == "segment" else r4(v) for k, v in row.items()} for row in d["segments"]
        ],
    }


@mcp.tool(annotations=READ_ONLY)
def unit_economics(
    group_by: str,
    filters: dict[str, list[str]] | None = None,
    signed_up_before_week: int | None = None,
) -> dict[str, Any]:
    """What each group of customers cost to win and has earned back so far, worst first.

    Earned = transaction revenue - transaction costs - dispute losses, to date. Not a forecast.
    earned_each is also the most that could have been paid to win one of those customers.
    left_total_gbp: earned minus cost to win, for the whole group. Negative = not paid back.
    too_new: groups with much newer customers. Before judging them, call this again with
    signed_up_before_week set to suggested_week.
    stands_out: costs that take far more of one group's revenue than of everyone's.
    group_by: one of segment, country, channel, partner_id, plan.
    """
    if group_by not in CUSTOMER_DIMS:
        raise ToolError(f"group_by must be one of: {', '.join(CUSTOMER_DIMS)}.")
    week = signed_up_before_week
    if week is not None and not 1 <= week <= LAST_WEEK:
        raise ToolError(f"signed_up_before_week must be from 1 to {LAST_WEEK}.")
    day0 = date.fromisoformat(WEEK0)
    before = str(day0 + timedelta(weeks=week)) if week else None
    where, params = _where("unit_economics", COHORT, filters)
    costs = ("transaction_costs", "dispute_losses")
    sql = (
        f"SELECT {group_by}, signup_date, CAST(cac AS TEXT) AS cac, CAST(revenue AS TEXT) AS "
        f"revenue, CAST(cost AS TEXT) AS {costs[0]}, CAST(dispute_cost AS TEXT) AS {costs[1]} "
        "FROM cust" + (f" WHERE {' AND '.join(where)}" if where else "")
    )
    args = (_query(sql, params), ("cac",), ("revenue",), costs)
    try:
        groups, everyone = (
            by_group(args[0], by, *args[1:], when="signup_date", before=before)[0]
            for by in (group_by, None)
        )
    except ValueError as e:
        raise ToolError(str(e)) from None

    def row(g: dict) -> dict:
        n = g["count"]
        return {
            "customers": int(n),
            "cost_to_win_each_gbp": round(g["cac"] / n, 2),
            "earned_each_gbp": round(g["earned"] / n, 2),
            "left_each_gbp": round(g["net"] / n, 2),
            "earned_per_1_spent": None if g["ratio"] is None else round(g["ratio"], 2),
            "left_total_gbp": round(g["net"], 2),
            "average_age_days": round(g["age_days"]),
            "share_of_revenue": {
                c: round(v / g["revenue"], 4) if g["revenue"] else None
                for c, v in g["costs"].items()
            },
            "dispute_losses_gbp": round(g["costs"]["dispute_losses"], 2),
        }

    return {
        "group_by": group_by,
        "filters": filters or {},
        "signed_up_before_week": week,
        "groups": [{group_by: g["group"], **row(g)} for g in groups],
        "everyone": row(everyone[0]),
        "too_new": too_new(groups),
        "suggested_week": (groups[0]["halfway"] - day0).days // 7,
        "stands_out": heavy_costs(groups),
        "not_included": "Plan fees, interest on balances, support, rewards and identity checks.",
    }


if __name__ == "__main__":
    mcp.run()
