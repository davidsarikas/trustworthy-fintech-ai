# fintech-data MCP server

> A read-only MCP server that gives agents the numbers they quote: metrics, segments and the onboarding funnel over the Quillfinch synthetic fintech dataset.

**Module:** AI Product Evals / Fintech Product Lab · **Status:** see [STATUS.md](../../STATUS.md) (R2) · **Needs:** Python 3.11+, `mcp` (installed below)

## Why it exists
A fintech agent that works out numbers in its own head will sometimes state ones that aren't true. This server is the agent's only source of figures, and it does the arithmetic too: before/after comparisons come back with the change already computed. The grounding check ([`evals/grounding.py`](../../evals/grounding.py)) can then test every number in an answer against what this server returned.

## Who it's for
- AI builders who want a realistic, safe data source for testing a fintech agent
- Product managers who want to ask a payments business "why did this move?" and get numbers they can check

## Install
From the repo root:

```bash
python -m pip install --group mcp                      # or --group dev for tests too
python datasets/quillfinch/generate.py --seed 42       # builds the data the server reads
```

**Claude Code** (from the repo root, so the relative path resolves):

```bash
claude mcp add fintech-data -- python mcp/fintech-data/server.py
```

Use the Python that has `mcp` installed (for example `.venv/bin/python`). A server added with `-s project` goes into `.mcp.json` and has to be approved the first time you start `claude`.

**Codex (not yet verified):** `codex mcp add fintech-data -- python /ABSOLUTE/PATH/mcp/fintech-data/server.py`, or add this to `~/.codex/config.toml`:

```toml
[mcp_servers.fintech-data]
command = "/ABSOLUTE/PATH/.venv/bin/python"
args = ["/ABSOLUTE/PATH/mcp/fintech-data/server.py"]
```

To read another generated copy, set `QUILLFINCH_DATA=/path/to/out` (in Codex: `env = { QUILLFINCH_DATA = "..." }`).

## Quickstart
Ask your agent: *"Using fintech-data, what was the KYC approval rate for DE small businesses in weeks 30–48 versus weeks 0–29?"* It should call:

```json
{"metric": "kyc_approval_rate", "filters": {"segment": ["small_business"], "country": ["DE"]},
 "weeks": [30, 48], "baseline_weeks": [0, 29]}
```

and get back (seed 42):

```json
{"value": 0.3744, "n": 617, "baseline_value": 0.8209, "baseline_n": 681,
 "change": -0.4465, "relative_change": -0.5439}
```

## Worked example
"Why did activation fall from week 40?"

1. `query_metric("activation_rate", weeks=[40, 48], baseline_weeks=[30, 39])` returns 0.3526 against 0.4151, a change of -0.0625.
2. The same query with `group_by=["channel"]` shows paid_social activation flat (0.2572 against 0.2539).
3. `query_metric("signups", group_by=["week"], filters={"channel": ["paid_social"]})` shows paid_social signups jumping from week 40.

So the overall rate fell because the mix shifted towards a low-activation channel, not because any channel got worse. That's the injected pattern P2 in the [data card](../../datasets/quillfinch/DATA_CARD.md), which this server never exposes.

## How it works
```mermaid
flowchart LR
  CSV[datasets/quillfinch/out/*.csv] --> L[load once into in-memory SQLite]
  L --> T1[describe_dataset]
  L --> T2[query_metric]
  L --> T3[funnel]
  L --> T4[decompose_change]
  L --> T5[unit_economics]
  T1 & T2 & T3 & T4 & T5 --> A[agent over stdio]
```

All of it is in [`server.py`](server.py):

- **Two base tables.** `cust` has one row per customer: signup week, dimensions, funnel flags, acquisition cost and lifetime transaction contribution. `txn` has one row per transaction, with that customer's dimensions attached.
- **`METRICS`** is a fixed catalogue of 19 metrics. Each has a SQL expression, a unit, a definition and its denominator, `n`.
- **Validation.** Metric names, dimensions and filter values must come from the catalogue or from the data. Week ranges must be inside 0–51. Values go in as SQL parameters; the agent never writes SQL.
- **Bounded results.** At most 200 rows; group by up to 2 entries. Rates and ratios are rounded to 4 decimal places, money to 2.
- **Errors** come back as MCP tool errors (`is_error`) that list the allowed values, so the agent can correct itself.
- **`decompose_change`** splits a rate metric's change into mix, rate and interaction effects across one dimension. It imports [`skills/growth-diagnosis/scripts/mix_rate.py`](../../skills/growth-diagnosis/scripts/mix_rate.py) rather than reimplementing it.
- **`unit_economics`** shows what each group of customers cost to win and has earned back, after dispute losses. It flags groups that are too new to judge and costs that stand out. It imports [`unit_economics.py`](../../skills/unit-economics-review/scripts/unit_economics.py) from the unit-economics-review skill.
- **No ground truth.** `ground_truth.json` is never read. A test checks that no tool output mentions patterns.

## Evaluation
- **Acceptance criteria (strategy §6):** every tool is read-only, validates its inputs and returns bounded results; there's a unit test per tool; install is documented for Claude Code and Codex, and verified in both. Codex verification moved to v0.2 (21 Dec 2026).
- **How to run the tests:** `pytest mcp`. This regenerates seed 42 into a temp folder, checks values against the data card, runs 17 bad-input cases, and calls the server over the real MCP protocol: in memory, and as a stdio subprocess launched from the repo root.
- **Last result:** see [STATUS.md](../../STATUS.md).

## Limitations
- There's no cohort retention curve or experiment tool yet. Unit economics covers what has been earned so far, not a forecast.
- Transaction metrics bucket by transaction week. Funnel and acquisition metrics bucket by signup week. Each result says which in `week_basis`.
- Contribution metrics exclude plan fees, float income and dispute losses. `unit_economics` counts dispute losses, but not plan fees or float income.
- Loading takes about 2 s on first call and holds the whole dataset (about 26 MB of CSV) in memory.
- It's built for one synthetic dataset. It isn't a general SQL-over-CSV server.

## Changelog
- 0.1 (unreleased): describe_dataset, query_metric with baseline comparison, funnel, decompose_change, unit_economics.

*Educational resource using synthetic data. Not financial, legal or compliance advice.*
