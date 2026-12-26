# Playbook: decision and operating cadence kit

> Four one-page templates for running a fintech product: what we're doing, why we decided it, how the week went, and which bets to stop. For product leaders in fintech and other regulated products.

**Module:** Product Leadership OS · **Status:** see [STATUS.md](../STATUS.md) · **Needs:** nothing for the templates; Python 3.11+ for the weekly review script

## Why it exists
Most leadership templates are empty boxes, so you can't tell what a good one looks like. Each of these comes filled in for Quillfinch, a made-up fintech with realistic problems in its data. The four examples tell one connected story, including a decision that was made and never carried out.

They're built to prevent four common mistakes:

| Template | The mistake it prevents |
|---|---|
| [Strategy on a page](templates/strategy-on-a-page.md) ([example](examples/strategy-on-a-page.md)) | A strategy that rules nothing out |
| [Decision record](templates/decision-record.md) ([example](examples/decision-record.md)) | Deciding, then never checking whether it worked |
| [Weekly business review](templates/weekly-business-review.md) ([example](examples/weekly-business-review.md)) | Reacting to numbers that aren't complete yet |
| [Quarterly bet review](templates/quarterly-bet-review.md) ([example](examples/quarterly-bet-review.md)) | Letting every project "continue" |

## Who it's for
- Product leaders setting up how a team decides and reviews its work
- Product managers who need to write one of these this week
- Builders who want a report with numbers that come from a tool, not from a model

## Install
For the templates, copy a file from [`templates/`](templates). There's nothing to install.

For the weekly review script, from the repo root:

```bash
python -m pip install --group mcp
python datasets/quillfinch/generate.py --seed 42
```

`--group` needs pip 25.1 or later.

## Quickstart
```bash
python playbook/weekly_review.py --week 44
```

It prints the tables for that week's review, ending with:

```text
| Alert | Where | Value | Based on |
| --- | --- | --- | --- |
| KYC approval | DE small business | 39.5% | 38 applicants |
| Losing money | EUR-PLN | -£6.20 | 557 transfers |
| Losing money | GBP-PLN | -£5.44 | 360 transfers |
| Card disputes | P04 | 3.4% | 415 payments |
```

## Worked example
Read the examples in the order they happened:

1. **[17 November, weekly review](examples/weekly-business-review.md).** Activation is down 7.1pp. The tables show why: paid social went from 21.5% to 51.6% of signups, and its customers activate less often. Onboarding didn't break. The alerts also show that transfers to Poland lose money.
2. **[19 November, decision record](examples/decision-record.md).** The team decides to correct the price.
3. **[5 January, quarterly bet review](examples/quarterly-bet-review.md).** One bet is scaled, one held, one stopped and one rerun because its test was broken. The review also checks the November decision against the data, and finds that the loss never stopped.
4. **[12 January, strategy on a page](examples/strategy-on-a-page.md).** Fixing what's already broken comes first.

This is right because each finding matches a problem deliberately planted in the data, listed in the [data card](../datasets/quillfinch/DATA_CARD.md).

## How it works
- **`templates/`** holds the blank versions, with short notes on how to use each one.
- **`examples/`** holds the filled versions. Each ends with the exact queries behind its numbers. Targets are marked `[target: ...]`, because they're choices, not data.
- **[`weekly_review.py`](weekly_review.py)** gets every figure from the [fintech-data server's](../mcp/fintech-data) functions and only formats them. It reports on signups from four weeks earlier, once they've had 28 days to activate, and on card payments from seven weeks earlier, once disputes have had 45 days to arrive.

The script writes the tables. A person writes the headline, the causes and the actions.

## Evaluation
- **Acceptance criteria:** each template has a filled fictional example. The weekly business review pulls its numbers from R2 (the fintech-data server). No content reflects any employer.
- **How to run the checks:** `pytest playbook`. It checks that:
  - each example has every section of its template
  - the weekly example matches the script's output exactly
  - the weekly review doesn't change when all later data is deleted, so it uses nothing the team couldn't have known
  - every number in the examples can be found in its listed sources
- **Last result:** see STATUS.md.

## Limitations
- **The number check can't judge words.** It confirms that a figure exists in the data, not that the sentence around it is true. A person has to read for that.
- **It misses some wrong numbers,** when the wrong figure happens to match another one in the same data. That's most likely for week numbers and small counts. Whole numbers up to 10 aren't checked.
- **Alert limits are illustrative.** Set your own, and set them before you look at the data.
- **Causes are guesses until checked.** The weekly review says what moved, not why.
- **The script only reads the Quillfinch data.** To use your own, fill the template by hand or change the script's queries.
- The templates haven't been tested with a real team.

## Changelog
- 0.1 (unreleased): first version.

*Educational resource. Not financial, legal or compliance advice.*
