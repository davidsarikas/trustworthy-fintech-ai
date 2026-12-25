# zero-to-one-bet-memo

> Turns a new product idea into a one-page bet memo: riskiest assumption, cheapest test that could prove it wrong, kill criteria with a date, and a pre-mortem. For product leaders in fintech and other regulated products.

**Module:** PM Skills · **Status:** see [STATUS.md](../../STATUS.md) · **Needs:** nothing (a Claude client)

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
Ask: "We want to build X for Y. We start on <date>. Write the bet memo." The output has six headings (the bet, riskiest assumption, cheapest falsifying test, kill criteria, pre-mortem, open inputs) and ends with the decision the owner has to make.

## Worked example
[examples/quillfinch-eur-invoicing.md](examples/quillfinch-eur-invoicing.md): EUR invoicing for UK small businesses at the fictional Quillfinch. The riskiest assumption is **permission** (the partner bank hasn't approved business EUR accounts), so the cheapest test is a written proposal to the bank plus 15 customer interviews, with no engineering. It's right because demand evidence is worth nothing until the product can legally be offered.

## How it works
Everything is in `SKILL.md`: six rules (no invented numbers, kill criteria set before the test, calendar test dates, no faked regulated offers, one page of at most 500 words, and nothing outside the memo) and a five-step method. No scripts: the memo has no arithmetic to delegate.

## Evaluation
- **Acceptance criteria:** a one-page memo with named kill criteria and a test date; a worked fictional example; tested on 3 prompts in Claude Code and Codex, with outputs saved (Codex moved to v0.2).
- **How to run the evals:** install the skill, ask each prompt in [tests/prompts.md](tests/prompts.md), save the output as `tests/<client>-<n>.md`, and check it against that prompt's pass conditions.
- **Last result:** see STATUS.md.

## Limitations
- **Memos can run slightly over the 500-word limit.** Models don't count their own words reliably: in the last test round (one run per prompt), one of three memos came to 505 words. Check the length before you share one.
- **Check facts and dates.** The same round got the start of the UK tax year wrong by a day, and proposed a test date when none was given. The saved outputs in [tests/](tests/) show both.
- The checks are read by a person, not scored by a script.
- It flags regulatory risk; it doesn't assess it. A compliance owner still decides what a test may say or offer.
- It can't tell whether a figure the user supplies is sensible; it only stops the model inventing its own.

## Changelog
- 0.1 (unreleased): first version.

*Educational resource. Not financial, legal or compliance advice.*
