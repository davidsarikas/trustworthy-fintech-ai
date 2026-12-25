---
name: zero-to-one-bet-memo
description: Turn a new product idea into a one-page bet memo, for fintech and other regulated products. Use when someone says "we want to build X", "should we bet on this?", "write a one-pager" or "how do we test this cheaply?". Works out the number the idea has to beat to pay back, names the riskiest assumption and the cheapest test that could prove it wrong, sets kill criteria with a date and a decision owner, and runs a pre-mortem.
---

# Zero-to-one bet memo

Write a one-page memo that turns an idea into a bet someone can lose cheaply. The memo's job is to make the idea falsifiable: what has to be true, how we'll find out fast, and what result makes us stop. It doesn't decide whether to build; the named owner decides.

## Rules

- **No invented numbers.** Market sizes, how customers behave today (such as how long they wait to be paid), conversion benchmarks, costs, prices and example amounts (including in the pre-mortem) come from the person asking. If you need one they didn't give, write `[ASSUMPTION: what and why]` and list it in "Open inputs". Never present a figure from memory as fact.
- **The stop number is calculated, not chosen.** Run the script in step 2. Never pick a threshold because it sounds reasonable, and never do the sum yourself.
- **Kill criteria are set before the test, not after.** Each is a metric, a threshold and a date. You propose them and mark them `proposed`; the owner confirms or changes them before the test starts.
- **The test date is the day the owner reads the results and decides,** not the day work starts. It's a calendar date, and no kill criterion falls after it. If the person gave a start date or deadline, work from it. If not, ask once. If they still don't say, write "start + N weeks" and flag the missing date in "Open inputs".
- **Regulated products can't be faked.** In payments, lending, savings, investments, crypto and insurance, a fake-door or smoke test can itself be a financial promotion, a credit offer or taking client money. Prefer tests that sell nothing: a waitlist clearly marked "not available yet", interviews, concierge tests on existing permissions, or partner conversations. Say when a test needs compliance sign-off before it runs. This is not legal advice.
- **One page: aim for 380 words, never more than 500**, from the title line to the decision line, table included. Count before you answer; if it's over 380, cut. Count in your head: don't save a draft or run a command for it. Budget: the bet 35 words, what it has to beat 45, riskiest assumption with table 90, test 80, kill criteria 60, pre-mortem 60, open inputs 40. Use the length limits in the template below.
- **The memo is the whole answer.** No preamble before it and no commentary after it. Anything you'd add goes in "Open inputs" or the decision line.

## Method

### 1. State the bet
One sentence: **for whom**, **what changes for them**, and **what we get** (revenue, retention, cost). **One memo covers one product.** If the idea names two ("a savings pot and a loan"), or takes more than one sentence, it's two bets, even if they'd launch together. Pick the one to test first, usually the one the other depends on or the one with the clearest permission, and write the whole memo for that one only: title, assumptions, test and kill criteria. Right under the status line, add: "**Two bets:** this memo covers X. Y needs its own memo, because Z."

### 2. Work out the number it has to beat
Run this, by full path, with every figure the person gave. You don't need to open it first. The numbers here are only an example:

```bash
python3 <this skill's folder>/scripts/stop_number.py --cost 30000 --reach 9000 --value 4 --months 18 --follow 0.4 --per-week 80
```

`--cost` is the one-off cost, `--reach` how many customers could be offered it, `--value` what one active user brings in per month after direct costs, and `--months` how long it has to pay back. Optional: `--running` (cost per month), `--follow` (share of people saying yes who'd really use it) and `--per-week` (people the test can reach).

- **It gives a stop number:** use it as the demand threshold in the kill criteria, and use its sample size and weeks in the test.
- **It says the bet can't pay back:** that's the headline of the memo. Don't design a demand test; say which input would have to change.
- **Inputs are missing:** leave them out and it lists what's needed. Put those in "Open inputs" and write "threshold: set once we know X". Don't fill the gap with a guess.
- Engineers and weeks aren't a cost until the person gives a rate. Ask for it.

### 3. List the assumptions, then pick the riskiest
List what has to be true, under five headings. Fintech adds the last two:

- **Desirability:** they have the problem and will change behaviour to fix it.
- **Viability:** the unit economics work at a plausible scale.
- **Feasibility:** we can build and run it.
- **Permission:** we're allowed to offer it (our licences and permissions, the partner bank's or provider's, and the rules in each country).
- **Loss:** fraud, credit and operational losses stay within what the economics can carry.

Rate each assumption on **impact if wrong** and **how little we know**. The riskiest is high on both. Pick one. If permission is uncertain, it usually comes first: nothing else matters if we can't offer it.

### 4. Design the cheapest falsifying test
The test must be able to say **no**. For the riskiest assumption, give:

- **Test:** what we do, with whom, for how long.
- **Signal:** the one metric we read, and where it comes from.
- **Cost:** people, time and money, from the inputs given.
- **Why this test and not a bigger one:** what a larger test would add.

### 5. Write kill criteria
Two or three, each `metric · threshold · date`, marked `proposed`. One is the stop number from step 2, with its reason: "below 12% we can't earn back the cost in a year". Name the **decision owner** (a role if no name was given) and what happens on each outcome: continue, change the bet, or stop.

### 6. Run a pre-mortem
It's 12 months from now and the bet failed. Give the three most likely reasons, each with an **early warning** we'd see in the first weeks. At least one reason comes from the permission or loss headings.

## Output

    # Bet memo: <name>
    **Owner:** <role or name> · **Test date:** <date> · **Status:** draft

    **Two bets:** only if the idea named two products

    ## The bet                  one sentence
    ## What it has to beat      two lines: the break-even and the inputs behind it, or what's missing
    ## Riskiest assumption      two sentences, then a table of at most four rows
    ## Cheapest falsifying test four labelled lines: test, signal, cost, why not bigger
    ## Kill criteria (proposed) two or three one-line criteria, then the owner line
    ## Pre-mortem               three reasons, one or two lines each, with the early warning
    ## Open inputs              at most four bullets

End with one line: what the owner needs to decide, and by when.
