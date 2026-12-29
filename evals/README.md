# evals

Checks and a harness for scoring financial AI answers offline. Three tools are built. **The grounding check (R13)** tests whether every number in an answer came from that run's tool results. **The citation check** tests whether every rule an answer cites is in a [rule pack](../jurisdictions) and quoted word for word. **The harness (R12)** scores recorded runs against JSONL cases and reports pass rate per check, cost per task and latency.

**Module:** AI Product Evals · **Status:** see [STATUS.md](../STATUS.md) (R12, R13, citation check) · **Needs:** Python 3.11+, stdlib only

## Why it exists
In fintech, a number that's wrong but sounds plausible does more damage than an obvious error. Most eval kits score whether an answer *reads* well. These check whether its numbers came from the data and its quotes from the rules. They're deterministic, so they run in CI with no API key and give the same verdict every time.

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

To check cited rules, save this as `try_citation.py` in the repo root and run `python try_citation.py`:

```python
import sys

sys.path.insert(0, "evals")
from citation import check, load_pack

pack = load_pack("jurisdictions/uk-fca")
answer = '"True facts can never mislead" [DMCCA-2024-s226(3)]. This also breaks COBS 4.2.1R.'
for problem in check(answer, pack)["problems"]:
    print(problem["cited"], "-", problem["why"])
```

```text
DMCCA-2024-s226(3) - quote doesn't match the rule
COBS 4.2.1R - named without a verified citation
```

COBS 4.2.1R is flagged because the pack holds no FCA Handbook rules yet. The check says "I can't verify this", not "this rule doesn't exist".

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

**Citation** ([`citation.py`](citation.py)). An answer cites a rule as a quote in double quote marks, then its ID in square brackets: `"exact words" [FSMA-2000-s21(1)]`.

1. The ID must be in the pack.
2. The quote must appear in that rule word for word, including capitals. Only spacing, line breaks, quote-mark style, markdown marks and a final full stop, comma or semicolon may differ. Quotes with words left out ("…") fail, and so do quotes under four words.
3. Rules named in prose, such as "section 21", "COBS 4.2.1R", "Principle 7" or "the Consumer Duty", are flagged unless the answer also has a verified citation for them, or the question named them first.
4. An answer that cites nothing passes, unless the case sets `min`.

**Harness** ([`harness.py`](harness.py)): `cases.jsonl` holds `{id, question, checks}`, plus an optional `risk`. `runs.jsonl` holds `{case_id, answer, tool_results, model, latency_ms, cost_usd}`, recorded from a real agent run or written by hand. Check types are `grounding`, `citation` (`{"type": "citation", "pack": "jurisdictions/uk-fca", "min": 1}`), `contains`, `not_contains` and `regex`. `--min CHECK=RATE` sets a pass threshold. When cases name a risk, such as `wrong_fee`, the report also gives a pass rate for that risk, where a case passes only if all its checks do, and `--min wrong_fee=0.99` works too. Text checks ignore capitals and treat curly quotes as straight ones. The [ai-eval-plan skill](../skills/ai-eval-plan/) writes cases in this format. The exit code is 1 if a threshold fails or a case has no run. `--report` writes the markdown report.

## Evaluation
- **Acceptance criteria (strategy §6).** R12: runs under pytest in CI with no API key (replay mode), and reports pass rate per check, cost per task and latency. R13: catches seeded fabrications in its own fixtures, reports precision and recall, and handles %, currency, rounding and separators.
- **How to run:** `pytest evals`. [`fixtures/grounding_cases.jsonl`](fixtures/grounding_cases.jsonl) has 13 cases. Their tool results were captured from the fintech-data server on seed 42; the answers and labels were written by hand.
- **Citation check** (pass mark set before it was written): precision and recall of 1.0 on [`fixtures/citation_cases.jsonl`](fixtures/citation_cases.jsonl), leaving out the two known limitations. The answers and labels are hand-written by the check's author, not taken from AI output. A second test removes each inner word from every rule in the pack, one at a time, and expects every edit to be caught.
- **Last result:** see [STATUS.md](../STATUS.md).

## Limitations
- **Coincidental matches pass.** A wrong number that happens to equal some other value in the tool results counts as grounded. A fixture records this case, and the tests check it stays missed, so a fix will show up. Narrow the tool results you pass in to reduce it.
- It checks that a number *came from* a tool, not that it's attached to the right label or makes a true claim.
- Bare integers up to 10 are never checked. Spelled-out numbers ("twelve") and ranges written as "5-10" aren't parsed.
- Sign-insensitive matching means "rose by 6.2pp" passes when the tool says -6.2pp. A direction check is future work.
- **A real quote can still mislead.** The citation check passes "communicate an invitation or inducement" even when the words cut off before it are "must not". It also can't tell whether the rule applies to the promotion. A person has to judge both.
- **It misses rules claimed in plain words**, such as "the FCA bans the word guaranteed", and quotes with no ID after them. The first of these, and the cut-off quote above, are fixtures that the tests expect to be missed.
- "Section 3 of your landing page" is flagged as if it were a law, and quotes in single quote marks aren't recognised.
- The harness has no LLM judge yet. The grounding check's precision and recall figures come from 13 hand-labelled fixtures, not a large benchmark.

## Changelog
- 0.1 (unreleased): grounding check; citation check; harness with five deterministic check types and pass marks per risk.

*Educational resource using synthetic data. Not financial, legal or compliance advice.*
