# growth-diagnosis skill

> A portable Agent Skill that teaches an assistant to explain why a growth metric moved: driver tree, segment and time decomposition, mix shift or rate change, and ranked hypotheses that each come with a check.

**Module:** PM Skills · **Status:** see [STATUS.md](../../STATUS.md) (R5) · **Needs:** nothing (Python 3.11+ for the optional script)

## Why it exists
"Why did activation drop?" is one of the most common questions a product team asks, and one of the easiest to answer wrongly. The classic mistake is to read a **mix shift** (more customers from a channel that always converts worse) as a **rate change** (onboarding got worse), and then fix the wrong thing. This skill makes the assistant rule out boring explanations first, separate mix from rate with arithmetic rather than by eye, and hand back hypotheses a person can check rather than a confident story.

## Who it's for
- Product managers and growth leads who need a first pass on a metric move before the weekly review
- AI builders who want a tested method to give an analysis agent (this repo's [growth-analyst](../../agents/growth-analyst) uses it as its instructions)

## Install
In Claude Code, the quickest way is the [two-command plugin install](../README.md#install-in-claude-code). Or copy the whole folder (`SKILL.md` plus `scripts/`) to where your client looks for skills:

| Client | Project | Personal |
|---|---|---|
| Claude Code | `.claude/skills/growth-diagnosis/` | `~/.claude/skills/growth-diagnosis/` |
| Codex (not yet verified) | `.agents/skills/growth-diagnosis/` | `~/.agents/skills/growth-diagnosis/` |

In the Claude apps, upload the folder as a ZIP under Settings, Capabilities, Skills.

## Quickstart
Ask: *"Our activation rate fell from 41% to 35% after week 40. Here's activation by channel for both periods: [table]. Why?"* The skill tells the assistant to pin down the change, check it's real, find the moving branch of the driver tree, run the mix/rate decomposition and return ranked hypotheses.

The decomposition script runs on its own:

```bash
echo '{"baseline": {"paid_social": [1000, 0.25], "organic": [3000, 0.48]},
       "current":  {"paid_social": [4000, 0.26], "organic": [3000, 0.47]}}' \
  | python skills/growth-diagnosis/scripts/mix_rate.py
```

The output shows the overall change split into `mix_effect`, `rate_effect` and `interaction_effect`, which add up to the change exactly, with the same split per segment.

## Worked example
On the Quillfinch dataset, with the [fintech-data server](../../mcp/fintech-data) connected: activation fell from 0.4151 (weeks 30–39) to 0.3526 (weeks 40–48). `decompose_change` by channel attributes -0.0611 of the -0.0624 change to mix and -0.004 to rate. So onboarding didn't get worse: the blend of signups moved towards a low-activation channel. That's planted pattern P2 in the [data card](../../datasets/quillfinch/DATA_CARD.md).

## How it works
- [`SKILL.md`](SKILL.md): the method in five steps, the output format, and how to use the fintech-data tools if they're present.
- [`scripts/mix_rate.py`](scripts/mix_rate.py): the decomposition, stdlib only. The MCP server's `decompose_change` tool imports this file, so the calculation exists once.

## Evaluation
- **Acceptance criteria (strategy §6):** works without data (the method alone) and with R2; every hypothesis has a stated check; distinguishes a mix shift from a rate change.
- **How to run:** `pytest skills` tests the decomposition script. The method is evaluated through the growth-analyst agent's eval suite, and by installing it in a scratch project and asking a question (see STATUS for whether that has been done).
- **Last result:** see [STATUS.md](../../STATUS.md).

## Limitations
- Without data it gives you a plan and asks for the figures it needs; it doesn't rank hypotheses until it has them.
- It diagnoses one metric at a time. It doesn't do forecasting, significance testing or experiment readouts (that's the planned experiment-readout skill).
- The decomposition works on rates with a known denominator. Additive metrics (revenue, volume) need a different split.
- It can say where and when a metric moved. Why is always a hypothesis until someone confirms it outside the data.

## Changelog
- 0.1 (unreleased): first version.

*Educational resource. Not financial, legal or compliance advice.*
