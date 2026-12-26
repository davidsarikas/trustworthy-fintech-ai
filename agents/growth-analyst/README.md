# growth-analyst agent

> A Python agent that answers "why did metric X move?" about a fintech business, using the growth-diagnosis skill as its method and a read-only MCP server as its only source of numbers, with every quoted figure checked against what the tools returned.

**Module:** PM Agents · **Status:** see [STATUS.md](../../STATUS.md) (R9) · **Needs:** Python 3.11+; Claude API access for live runs only

## Problem
When a growth metric moves, someone has to slice it by segment and week, separate real changes from artefacts, and write it up before anyone can decide anything. An AI assistant can do that first pass quickly, but in fintech a plausible wrong number (an invented count, a ratio worked out in the model's head) is worse than no answer. This agent does the first pass and makes every number checkable.

## ROI case
The value is analyst time saved on first-pass diagnosis, provided the answers are trustworthy enough to act on. Measure both before relying on it:
- **Cost per question:** recorded for every live run (see STATUS). Compare it with the cost of the analyst hours a first-pass diagnosis takes in your team.
- **Trust:** the share of answers that pass the grounding check and find the planted pattern. A cheap answer that has to be re-checked by hand saves nothing.

No savings figures are claimed here; they depend on your team and haven't been measured.

## Who it's for
- Product and growth leads who want a grounded first pass on a metric move
- AI builders who want a small, readable reference for an agent whose numbers can be audited

## Install
From the repo root:

```bash
python -m pip install --group agent                    # mcp + anthropic
python datasets/quillfinch/generate.py --seed 42
```

Live runs need Claude API credentials: `ant auth login` (Anthropic's CLI, a browser sign-in to the Claude Console), or an `ANTHROPIC_API_KEY` environment variable. Tests and replay need neither.

## Quickstart
```bash
python agents/growth-analyst/growth_analyst.py ask "Activation dropped from around week 40. Is onboarding getting worse?"
```

It prints the answer, then the model, the number of turns, the latency and the cost. Run the eval suite (live, billed) with `python agents/growth-analyst/growth_analyst.py eval`. It writes `evals/runs.jsonl` plus a markdown report and exits 1 if any threshold is missed.

## Worked example
The eval suite asks three questions, each aimed at a pattern planted in the [Quillfinch data](../../datasets/quillfinch/DATA_CARD.md):

| Case | Question | A good answer finds |
|---|---|---|
| `p1-kyc-approval` | KYC approval slipped in the second half. Why? | The fall is concentrated in DE small businesses (P1) |
| `p2-activation-mix` | Activation dropped from week 40. Is onboarding worse? | No: it's a mix shift to paid_social (P2) |
| `a1-recent-cohorts` | The last two weeks' cohorts activate far less. Worried? | Not yet: those cohorts haven't had time to activate (A1) |

The latest live run's answers, every tool result, and their cost and latency are in [`evals/runs.jsonl`](evals/runs.jsonl), with the scored report in [`evals/runs.md`](evals/runs.md). Earlier runs, including the failed first one, are kept as `runs-1` and `runs-2`. STATUS summarises all three.

## How it works
```mermaid
flowchart LR
  Q[question] --> L[agent loop<br/>growth_analyst.py]
  S[skills/growth-diagnosis/SKILL.md] -->|system prompt| L
  L <-->|tool calls| M[mcp/fintech-data<br/>stdio]
  L <-->|Messages API| C[Claude]
  L --> R[run record: answer, every tool result,<br/>tokens, cost, latency]
  R --> G[evals/harness.py<br/>grounding + regex checks]
```

- **Instructions:** the skill's `SKILL.md`, plus a short section on the agent's situation and the number rule. The method text isn't copied into the agent.
- **Tools:** the four it was evaluated with (`describe_dataset`, `query_metric`, `funnel`, `decompose_change`), even though the MCP server now offers more. The server does all the arithmetic.
- **Loop:** a manual Messages API tool loop (`claude-opus-5-5`, adaptive thinking, effort `high`, prompt caching, at most 20 turns). It's manual rather than the SDK's tool runner so that it can record every tool result for the grounding check. Server-side refusal fallback (`fallbacks: "default"`) is on, so a declined request is retried on a fallback model rather than failing.
- **Cost:** computed from each response's token usage at the prices in `PRICES` (checked 20 Dec 2026).

## Evaluation
- **Acceptance criteria (strategy §6):** finds R1's growth patterns at or above the thresholds set in its eval suite; 100% of the numbers it quotes pass R13; offline replay mode needs no API key.
- **Thresholds** ([`evals/thresholds.json`](evals/thresholds.json), set before the first run): grounding 100%, pattern-finding checks 100%, no-advice checks 100%.
- **How to run:** `pytest agents` runs offline. A scripted model drives the real MCP server, and the recorded live run in `evals/runs.jsonl` is re-scored with no API key; the test checks that the scores match the recorded report. `growth_analyst.py eval` makes a new live run (billed).
- **Last result:** see [STATUS.md](../../STATUS.md).

## Limitations
- Three eval cases is a smoke test, not a benchmark. Pattern checks are keyword regexes, so they can pass an answer that names the right segment for the wrong reason. An LLM judge is planned.
- The grounding check misses a wrong number that happens to equal another value the tools returned (see [evals/README.md](../../evals/README.md)).
- It knows only the Quillfinch dataset. Pointing it at real data means writing a server with the same tools over your warehouse.
- Live answers vary between runs. Recorded runs show what one run did, not what every run will do.
- The grounding check flags any number above 10 that no tool returned, including numbers in suggested checks ("at 7 and 14 days old"). The first live run failed its threshold on exactly that. The fix was to the agent's rule, not the checker; the two runs since have passed.
- The model can still do small sums the checker ignores, such as converting a week number to a date.
- If a refusal fallback serves a turn, that turn's cost is priced at the serving model's rates in `PRICES`, or left unpriced if the model isn't listed.

## Changelog
- 0.1 (unreleased): first version. The loop is now shared with [commercial-analyst](../commercial-analyst), and `eval` asks its questions at the same time.

*Educational resource using synthetic data. Not financial, legal or compliance advice.*
