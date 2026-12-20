# evals

Checks and a harness for scoring financial AI answers offline. Two tools are built. **The grounding check (R13)** tests whether every number in an answer came from that run's tool results. **The harness (R12)** scores recorded runs against JSONL cases and reports pass rate per check, cost per task and latency.

**Module:** AI Product Evals · **Status:** see [STATUS.md](../STATUS.md) (R12, R13) · **Needs:** Python 3.11+, stdlib only

## Why it exists
In fintech, a number that's wrong but sounds plausible does more damage than an obvious error. Most eval kits score whether an answer *reads* well. These check whether its numbers are *true*. They're deterministic, so they run in CI with no API key and give the same verdict every time.

## Who it's for
- AI builders who need a release gate for an agent that quotes figures
- Product managers who want to know how often an assistant makes numbers up, measured rather than guessed

## Install
Nothing beyond Python. For the tests: `python -m pip install --group dev`.

## Quickstart
```bash
python evals/harness.py --cases evals/examples/cases.jsonl --runs evals/examples/runs.jsonl --min grounding=1.0
```

The example ships three hand-written runs (not model output). One of them invents a figure on purpose, so the run fails with exit code 1:

```
| grounding | 2/3 | 67% | 100% |
...
- `kyc-approvals` grounding: ungrounded: 240
```

In Python:

```python
from grounding import check

check("Approval fell to 37.4% from 82.1%.", tool_results)["passed"]
```

## Worked example
The tool returned `{"value": 0.3744, "baseline_value": 0.8209, "change": -0.4465}`.

| Answer says | Verdict | Why |
|---|---|---|
| 37.4% | grounded | 0.3744 is 37.44%, which rounds to 37.4 at the precision written |
| a 44.6pp fall | grounded | Matches the change, ignoring its sign |
| about 37% | grounded | Matches at whole-number precision |
| 38% | **ungrounded** | 37.44% doesn't round to 38 |
| roughly 240 businesses | **ungrounded** | No tool returned 240 |
| about 14x higher | **ungrounded** | A ratio worked out in the answer's own words, not by a tool |

## How it works
**Grounding** ([`grounding.py`](grounding.py)):

1. Extract every number from the answer with its written precision, unit (`%`, `pp`, `x`, `k`, `m`, `bn`), currency sign and minus sign. ISO dates and IDs such as `P07`, `EXP-01` and `Q4` are skipped.
2. Collect every number anywhere in the tool-result JSON.
3. A claim is grounded if any tool value matches it within half a unit of its last written digit. Percentages match a fraction (0.3744) or a percentage (37.44). `k`, `m` and `bn` are scaled. Sign is ignored, because "fell by 6.2pp" quotes -0.062.
4. Claims that aren't grounded are still allowed if they appear in the question, are passed in as `allow`, or are plain integers up to 10 ("top 3").

**Harness** ([`harness.py`](harness.py)): `cases.jsonl` holds `{id, question, checks}`. `runs.jsonl` holds `{case_id, answer, tool_results, model, latency_ms, cost_usd}`, recorded from a real agent run or written by hand. Check types are `grounding`, `contains`, `not_contains` and `regex`. `--min CHECK=RATE` sets a pass threshold. The exit code is 1 if a threshold fails or a case has no run. `--report` writes the markdown report.

## Evaluation
- **Acceptance criteria (strategy §6).** R12: runs under pytest in CI with no API key (replay mode), and reports pass rate per check, cost per task and latency. R13: catches seeded fabrications in its own fixtures, reports precision and recall, and handles %, currency, rounding and separators.
- **How to run:** `pytest evals`. [`fixtures/grounding_cases.jsonl`](fixtures/grounding_cases.jsonl) has 13 cases. Their tool results were captured from the fintech-data server on seed 42; the answers and labels were written by hand.
- **Last result:** see [STATUS.md](../STATUS.md).

## Limitations
- **Coincidental matches pass.** A wrong number that happens to equal some other value in the tool results counts as grounded. A fixture records this case, and the tests check it stays missed, so a fix will show up. Narrow the tool results you pass in to reduce it.
- It checks that a number *came from* a tool, not that it's attached to the right label or makes a true claim.
- Bare integers up to 10 are never checked. Spelled-out numbers ("twelve") and ranges written as "5-10" aren't parsed.
- Sign-insensitive matching means "rose by 6.2pp" passes when the tool says -6.2pp. A direction check is future work.
- The harness has no LLM judge yet. The precision and recall figures come from 13 hand-labelled fixtures, not a large benchmark.

## Planned
- Citation check: every cited rule must exist in a rule pack, quoted exactly (v0.2)

## Changelog
- 0.1 (unreleased): grounding check; harness with four deterministic check types.

*Educational resource using synthetic data. Not financial, legal or compliance advice.*
