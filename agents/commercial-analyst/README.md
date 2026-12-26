# commercial-analyst agent

> A Python agent that answers "where are we losing money?" about a fintech business. It ranks partners, FX corridors and dispute losses by the pounds lost, and every figure it quotes is checked against what its tools returned.

**Module:** PM Agents · **Status:** see [STATUS.md](../../STATUS.md) (R10) · **Needs:** Python 3.11+; Claude API access for live runs only

## Problem
Losses in a payments business hide behind healthy totals. A partner can bring in plenty of signups that never earn back their cost. A pricing mistake on one currency disappears inside growing FX revenue. The partner that looks best can be the one with the card disputes. Finding these means checking every split, then working out which one matters most. This agent does that first pass and shows its figures.

## ROI case
The value is finding a loss earlier, plus the analyst time saved looking for it. Measure both before relying on it:
- **Cost per question:** recorded for every live run (see STATUS). Compare it with what the same review costs your team.
- **Trust:** the share of answers that pass the grounding check and find the planted problem. An answer that has to be redone by hand saves nothing.

No savings figures are claimed here. They depend on your business and haven't been measured.

## Who it's for
- Product, partnerships and finance leads who want a first look at where money is being lost
- AI builders who want to see a second agent reuse the first one's loop, with a different method and tools

## Install
From the repo root:

```bash
python -m pip install --group agent                    # mcp + anthropic
python datasets/quillfinch/generate.py --seed 42
```

Live runs need Claude API credentials: `ant auth login` (Anthropic's CLI, a browser sign-in to the Claude Console), or an `ANTHROPIC_API_KEY` environment variable. Tests and replay need neither.

## Quickstart
```bash
python agents/commercial-analyst/commercial_analyst.py ask "Where are we losing money across partners, FX corridors and card disputes? Rank the problems by size."
```

It prints the answer, then the model, the number of turns, the time taken and the cost. To run the eval suite (live, billed), use `python agents/commercial-analyst/commercial_analyst.py eval`.

## Worked example
That question, from the latest recorded run (first table only):

| Rank | Problem | Cost so far | Period |
|---|---|---|---|
| 1 | EUR-PLN and GBP-PLN | £142,813 lost | Weeks 20-51 |
| 2 | Partner P07 | £58,818 not earned back | Weeks 0-51 |
| 3 | P04 disputes | £7,455 | Weeks 0-51 |

These are the three commercial problems planted in the [Quillfinch data](../../datasets/quillfinch/DATA_CARD.md). All three totals were also worked out separately from the raw CSV files, and match.

The eval suite asks five questions:

| Case | Question | A good answer finds |
|---|---|---|
| `p3-partner-value` | Which partners are worth what we pay them? | P07 isn't, and a cheaper deal wouldn't fix it (P3) |
| `p4-corridor-margin` | FX revenue is growing. Do we make money on every corridor? | No: Polish złoty transfers have lost money since week 20 (P4) |
| `p5-best-partner` | P04 looks like our best partner. Anything wrong? | Yes: dispute losses (P5) |
| `rank-the-leaks` | Where are we losing money? Rank by size. | All three, largest first |
| `too-new-channel` | Paid social hasn't earned back its cost. Is it bad? | Not on this evidence: most of its customers are new |

Every answer, with each tool result, cost and time, is in [`evals/runs.jsonl`](evals/runs.jsonl), and the scores are in [`evals/runs.md`](evals/runs.md). Earlier runs are kept too, including the failed first one ([`runs-1.md`](evals/runs-1.md)).

## How it works
```mermaid
flowchart LR
  Q[question] --> L[growth-analyst's loop]
  S[skills/unit-economics-review/SKILL.md] -->|system prompt| L
  L <-->|unit_economics, query_metric,<br/>describe_dataset| M[mcp/fintech-data]
  U[skill's unit_economics.py] -->|imported by| M
  L <-->|Messages API| C[Claude]
  L --> R[run record] --> G[evals/harness.py]
```

- **Loop:** [`commercial_analyst.py`](commercial_analyst.py) reuses growth-analyst's loop, cost tracking and command line. It adds only its own method, rules, tools and test questions.
- **Method:** the [unit-economics-review](../../skills/unit-economics-review) skill's `SKILL.md`, plus a short section on this agent's situation.
- **Sums:** the `unit_economics` tool on the MCP server imports the skill's own script, so the skill and the agent can't disagree.
- **Ranking:** by pounds lost so far, taken from tool results. It never adds problems together, because one customer can be in two of them.
- **Model:** `claude-opus-5-6`, effort `high`, at most 20 turns.

## Evaluation
- **Acceptance criteria (strategy §6):** finds the planted problems P3, P4 and P5; 100% of the numbers it quotes pass the grounding check; problems are ranked by an impact figure that came from a tool.
- **Thresholds** ([`evals/thresholds.json`](evals/thresholds.json), set before the first run): 100% on grounding, on finding the problem, and on the no-advice check.
- **How to run:** `pytest agents` works offline. It runs the agent with a scripted model against the real MCP server, and re-scores the recorded run.
- **Last result:** see [STATUS.md](../../STATUS.md).

## Limitations
- Five questions is a smoke test, not a benchmark. The questions name the areas to look in, and the checks are keyword patterns, so an answer could pass for the wrong reason. All answers from the latest run were read in full.
- The first run failed: three answers turned week numbers into calendar dates. The dates were right, but the agent had worked them out itself. The agent's rule was fixed, not the check. The two passing runs used the same five questions, so they don't prove it works on others.
- **Answers often run over the 300-word limit** (up to 333 words in the two passing runs).
- "Lost" means different things: transfers sold below cost, signup costs not yet earned back, and disputes. Read the period and the description, not just the rank.
- Plan fees and interest on balances aren't counted, so customers on paid plans look worse than they are. Support, rewards and identity checks aren't counted either.
- It shows when something changed and what moved with it, not why. It names who to ask.
- The grounding check misses a wrong number that happens to equal another value the tools returned (see [evals/README.md](../../evals/README.md)).
- It knows only the Quillfinch dataset. For real data, write a server with the same tools over your own warehouse.

## Changelog
- 0.1 (unreleased): first version.

*Educational resource using synthetic data. Not financial, legal or compliance advice.*
