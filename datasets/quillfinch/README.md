# Quillfinch synthetic fintech dataset

> A year of data from a fictional payments and FX company, with seven known problems planted in it, so you can test whether an analyst, human or AI, finds the right answer.

**Module:** Datasets (Fintech Product Lab) · **Status:** see [STATUS.md](../../STATUS.md) (R1) · **Needs:** Python 3.11+, nothing else

## Why it exists

You can't evaluate an AI analyst on real company data you can't share, and you can't evaluate it on random data because there's no right answer. This dataset is realistic enough to analyse and its ground truth is known: every planted pattern is documented, machine-readable and tested. That makes it a fair exam for growth, commercial and experiment-readout agents.

## Who it's for

- Product managers practising growth diagnosis, unit economics or experiment readouts on realistic fintech data
- AI builders who need a reproducible, shareable dataset with known answers to evaluate agents against
- Anyone teaching product analytics who wants questions with traps in them, such as mix shifts, sample ratio mismatches and right-censoring

## Install

Nothing to install. It's stdlib only.

```bash
git clone https://github.com/davidsarikas/trustworthy-fintech-ai.git
cd trustworthy-fintech-ai
```

## Quickstart

```bash
python datasets/quillfinch/generate.py --seed 42
```

Expected output (seed 42):

```
partners                        8 rows
customers                  31,277 rows
onboarding_events         102,832 rows
accounts                   24,002 rows
transactions              299,087 rows
disputes                      333 rows
experiments                     2 rows
experiment_assignments      5,458 rows
Wrote .../datasets/quillfinch/out in 2.8s (seed 42)
```

The files go to `datasets/quillfinch/out/` (use `--out DIR` to change this). Open them in any spreadsheet, SQL tool or notebook.

## Worked example: "Why did activation fall in Q4?"

Week 40 onwards, overall activation drops from 41.5% to 35.3% while signups jump from 561 to 944 a week. A quick reading says "onboarding got worse". Split it by `channel`, though, and every channel's activation rate is flat, paid_social included (25.4% → 25.7%). What changed is the mix: paid_social went from 20% to 50% of signups. The right answer is *"we bought a lot of lower-intent users"*, which is pattern **P2** in the [data card](DATA_CARD.md#injected-patterns-ground-truth).

Try it in Claude or ChatGPT: upload `customers.csv` and `onboarding_events.csv` and paste:

```
Activation rate (first_transfer / signups, by signup week) fell from week 40.
Diagnose why. Decompose by channel, segment and country before concluding,
and tell me whether this is a rate change or a mix shift.
```

## How it works

```mermaid
flowchart LR
  C[Constants and injected<br/>patterns P1-P7] --> G[generate.py<br/>seeded RNG streams]
  G --> T[(8 CSV tables)]
  G --> J[ground_truth.json]
  T & J --> X[test_dataset.py<br/>proves each pattern<br/>is observable]
```

- `generate.py` simulates week by week: signups → funnel → accounts → transactions until churn → disputes. The experiments are applied during the funnel step.
- Patterns are plain constants at the top of `generate.py`. The same constants drive the data and `ground_truth.json`, so they can't drift apart.
- Full schema, definitions and limitations: [DATA_CARD.md](DATA_CARD.md).

## Evaluation

**Acceptance criteria** (from [strategy §6](../../docs/strategy.md#6-the-initial-15-resources)):
- Stdlib only.
- The same seed gives byte-identical output (hash test).
- No real personal data.
- The data card lists every injected pattern as ground truth for evals.
- It generates in under 10 s.

**How to run the tests:**

```bash
python -m pip install --group dev   # pytest and ruff; needs pip 25.1+
pytest datasets/quillfinch
```

The 14 tests cover determinism, the pinned checksum, generation time, the absence of personal-data columns, referential integrity, and **each injected pattern and artefact is measurably present**. Last result: see STATUS.md.

## Limitations

There's no seasonality, no FX rate history, no refunds, and churn is a constant hazard. All rates are illustrative and are **not** market or regulatory benchmarks. The full list is in [DATA_CARD.md](DATA_CARD.md#limitations-deliberate-simplifications). Patterns are verified on six seeds; other seeds are very likely, but not guaranteed, to show them as clearly.

## Changelog

- Unreleased: first version (R1).

*Educational resource. Fictional data. Not financial, legal or compliance advice.*
