# unit-economics-review

> Works out whether a customer, partner or segment earns back what they cost to win, how soon, and which assumption the answer depends on. For product managers and founders in fintech.

**Module:** PM Skills · **Status:** see [STATUS.md](../../STATUS.md) · **Needs:** a Claude client; Python 3.11+ for the calculator

## Why it exists
Unit economics usually go wrong in three ways: a cost is left out, cost per signup is mistaken for cost per customer, or new customers are judged before they've had time to earn. And if an AI does the sums itself, the numbers may be wrong too. Here a script does every sum, and the skill checks for the three mistakes.

It also doesn't stop at a ratio. It tells you how far each assumption can slip before the answer changes.

## Who it's for
- Product managers deciding whether to spend more on a channel, partner or segment
- Founders preparing for an investor or budget conversation
- Anyone with a CSV of revenue and costs who wants to know who loses money

## Install
In Claude Code, the quickest way is the [two-command plugin install](../README.md#install-in-claude-code). Or copy the folder into your client's skills directory:

| Client | Repo-level | User-level |
|---|---|---|
| Claude Code | `.claude/skills/unit-economics-review/` | `~/.claude/skills/unit-economics-review/` |
| Codex (not yet verified) | `.agents/skills/unit-economics-review/` | `~/.agents/skills/unit-economics-review/` |

```bash
mkdir -p .claude/skills && cp -R skills/unit-economics-review .claude/skills/
```

In Claude.ai, upload the folder as a skill, or paste `SKILL.md` into a project's instructions.

## Quickstart
Ask: "We pay £30 per signup, 40% become active, and each brings in £7 a month and costs £1.50 to serve. We lose 5% a month. Does that pay back?" Or put a CSV in your project and ask "which partners lose money?"

The calculator also runs on its own:

```bash
python skills/unit-economics-review/scripts/unit_economics.py --cac ads=28 --cac kyc=2 --activation 0.4 --revenue fx=4 --revenue plan=3 --cost processing=1.5 --churn 0.05
```

It starts with the verdict, then shows how far each input can move:

```text
VERDICT: PAYS BACK in month 23, BUT FRAGILE: it stops paying back if activation is 20% worse.
...
- activation: 40.0% to 32.0% leaves -0.35; to break even it must be at least 32.4%
- ads: 28.00 to 33.60 leaves 1.46; to break even it must be at most 35.06
```

## Worked example
[`examples/partners.csv`](examples/partners.csv) holds totals for the eight partners of Quillfinch, a made-up fintech:

```bash
python skills/unit-economics-review/scripts/unit_economics.py skills/unit-economics-review/examples/partners.csv --by partner --count signups --cac acquisition_cost --revenue fx_spread --revenue transfer_fees --revenue card_interchange --cost transaction_costs --cost dispute_losses
```

```text
NOT YET PAID BACK: P07

| partner | customers | cost to win, each | earned so far, each | left, each | earned per 1.00 spent | left, total |
| --- | --- | --- | --- | --- | --- | --- |
| P07 | 651 | 95.00 | 4.65 | -90.35 | 0.05 | -58,818.31 |
| P05 | 682 | 40.00 | 42.88 | 2.88 | 1.07 | 1,963.96 |
```

P07 is right: it's a problem planted in the data ([data card](../../datasets/quillfinch/DATA_CARD.md), pattern P3). Now run it again without `--cost dispute_losses`. Partner P04 becomes the best of the eight, because the losses from its fraud problem (pattern P5) have disappeared from view. With them included, the script points it out: `STANDS OUT: dispute_losses takes 14.9% of revenue from P04`.

For real answers from Claude, see [figures](tests/claude-code-figures.md), [a CSV](tests/claude-code-csv.md) and [missing inputs](tests/claude-code-missing-inputs.md).

## How it works
- **[`SKILL.md`](SKILL.md)** holds the rules, a checklist of fintech revenue and cost lines, and the output format.
- **[`scripts/unit_economics.py`](scripts/unit_economics.py)** does the sums, using the standard library only.
  - **From figures:** it adds up what one signup earns over 36 months, assuming a steady share of customers leaves each month. It then makes each input 20% worse in turn, and finds the value at which it only just pays back.
  - **From a CSV:** it totals each group and flags the ones whose customers are too new to compare. It can compare only customers who signed up before a date, and points out costs that are unusually high for one group. It prints totals only, never rows.

## Evaluation
- **Acceptance criteria:** ships `scripts/unit_economics.py` (standard library, with a self-check) so the arithmetic isn't done by the LLM. Flags the assumptions that drive most of the outcome. Example on R1 (Quillfinch) data.
- **How to run the checks:** `pytest skills/unit-economics-review` tests the calculator. For the skill, ask each prompt in [tests/prompts.md](tests/prompts.md) and check the answer against its pass conditions.
- **Last result:** see STATUS.md.

## Limitations
- **It assumes steady churn and steady revenue.** Real customers often leave fastest in the first months, so the true payback may differ.
- **It leaves out fixed costs,** such as salaries, and the fact that money later is worth less than money now.
- **Inputs are tested one at a time.** Two going wrong together is worse than either line shows.
- **The 20% test treats every input alike.** Some of yours may be more certain than others.
- **A CSV shows the past, not a forecast.** "Too new" means a group's customers are on average less than three-quarters as old as the average across all groups. That's a rough cut-off, not a statistical test.
- **It can't spot a cost you didn't mention.** The skill asks about common ones; you know your business.
- **Claude can still add its own colour.** In the saved tests it made one general claim about paid social that nobody supplied, and made up example figures to explain a point. Check any statement that isn't in the script's output.
- **It's told not to look at rows in your file, but that's an instruction, not a lock.** It broke the rule in one trial before the rule was made firmer. Remove names, emails and account numbers first.
- Lending needs more than this: credit losses arrive late and in clusters.

## Changelog
- 0.1 (unreleased): first version.

*Educational resource. Not financial, legal or compliance advice.*
