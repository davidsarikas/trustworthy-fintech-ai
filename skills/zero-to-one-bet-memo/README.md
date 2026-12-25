# zero-to-one-bet-memo

> Turns a new product idea into a one-page bet memo: the number it has to beat to pay back, the riskiest assumption, the cheapest test that could prove it wrong, kill criteria with a date, and a pre-mortem. For product leaders in fintech and other regulated products.

**Module:** PM Skills · **Status:** see [STATUS.md](../../STATUS.md) · **Needs:** a Claude client; Python 3.11+ for the stop-number script

## Why it exists
New-product memos tend to argue for the idea. This one is built to find the fastest, cheapest way to learn the idea is wrong, and to fix the stop condition before anyone is attached to the result. In regulated products the usual shortcut, a fake-door test, can itself be a financial promotion or a credit offer, so the skill adds **permission** and **loss** to the standard desirability, viability and feasibility checks.

## Who it's for
- Product leaders who need to decide whether a new bet gets engineering time
- Founders writing the one-pager before a partner-bank or investor conversation

## Install
In Claude Code, the quickest way is the [two-command plugin install](../README.md#install-in-claude-code). Or copy the folder into your client's skills directory:

| Client | Repo-level | User-level |
|---|---|---|
| Claude Code | `.claude/skills/zero-to-one-bet-memo/` | `~/.claude/skills/zero-to-one-bet-memo/` |
| Codex (not yet verified) | `.agents/skills/zero-to-one-bet-memo/` | `~/.agents/skills/zero-to-one-bet-memo/` |

```bash
mkdir -p .claude/skills && cp -R skills/zero-to-one-bet-memo .claude/skills/
```

In Claude.ai, upload the folder as a skill, or paste `SKILL.md` into a project's instructions.

## Quickstart
Ask: "We want to build X for Y. We start on <date>. Write the bet memo." Give it the four figures that set the stop number, even roughly: **what it costs to build, how many customers could be offered it, what one user is worth a month, and how long it has to pay back.** Without them you still get the memo, with a list of what's missing.

The calculator also runs on its own:

```bash
python skills/zero-to-one-bet-memo/scripts/stop_number.py --cost 60000 --reach 4000 --value 25 --months 12 --follow 0.3 --per-week 60
```

It answers: 200 active users (5.0% of customers) to break even, so stop below 16.7% saying yes if 30% of them follow through, and put about 77 people in front of the test.

## Worked example
For a real saved answer with a calculated stop number, see [tests/claude-code-stop-number.md](tests/claude-code-stop-number.md).

[examples/quillfinch-eur-invoicing.md](examples/quillfinch-eur-invoicing.md) shows the method without one: EUR invoicing for UK small businesses at the fictional Quillfinch. The riskiest assumption is **permission** (the partner bank hasn't approved business EUR accounts), so the cheapest test is a written proposal to the bank plus 15 customer interviews, with no engineering. It's right because demand evidence is worth nothing until the product can legally be offered.

## How it works
`SKILL.md` holds the rules and a six-step method. [`scripts/stop_number.py`](scripts/stop_number.py) works out the break-even share of customers, the result to stop below, and how many people the test needs. It uses the standard library only and has its own tests.

## Evaluation
- **Acceptance criteria:** a one-page memo with named kill criteria and a test date; a worked fictional example; tested on 3 prompts in Claude Code and Codex, with outputs saved (Codex moved to v0.2).
- **How to run the evals:** install the skill, ask each prompt in [tests/prompts.md](tests/prompts.md), save the output as `tests/<client>-<n>.md`, and check it against that prompt's pass conditions.
- **Last result:** see STATUS.md.

## Limitations
- **Thresholds that aren't the stop number are Claude's suggestions**, such as "5 of 8 interviews". Set your own.
- **Memos can run over the 500-word limit.** Claude doesn't count its own words reliably: the latest saved memo is 517 words. Check the length before you share one.
- **Check facts and dates.** It can state rules, or things about your company, that you didn't tell it. An earlier test got the start of the UK tax year wrong by a day, and proposed a test date when none was given. The saved outputs in [tests/](tests/) show both.
- The checks are read by a person, not scored by a script.
- It flags regulatory risk; it doesn't assess it. A compliance owner still decides what a test may say or offer.
- **The stop number is a floor.** It assumes everyone starts on day one and stays, so the true bar is higher. It's only as good as the figures you give it, above all the share of people who say yes and then follow through.
- It can't tell whether a figure the user supplies is sensible; it only stops the model inventing its own.

## Changelog
- 0.1 (unreleased): first version.

*Educational resource. Not financial, legal or compliance advice.*
