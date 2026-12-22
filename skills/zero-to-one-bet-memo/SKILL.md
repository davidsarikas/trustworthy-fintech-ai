---
name: zero-to-one-bet-memo
description: Turn a new product idea into a one-page bet memo, for fintech and other regulated products. Use when someone says "we want to build X", "should we bet on this?", "write a one-pager" or "how do we test this cheaply?". Names the riskiest assumption, the cheapest test that could prove it wrong, kill criteria with a test date and a decision owner, and a pre-mortem.
---

# Zero-to-one bet memo

Write a one-page memo that turns an idea into a bet someone can lose cheaply. The memo's job is to make the idea falsifiable: what has to be true, how we'll find out fast, and what result makes us stop. It doesn't decide whether to build; the named owner decides.

## Rules

- **No invented numbers.** Market sizes, conversion benchmarks, costs, prices and example amounts (including in the pre-mortem) come from the person asking. If you need one they didn't give, write `[ASSUMPTION: what and why]` and list it in "Open inputs". Never present a figure from memory as fact.
- **Kill criteria are set before the test, not after.** Each is a metric, a threshold and a date. You propose them and mark them `proposed`; the owner confirms or changes them before the test starts.
- **A test date is a calendar date.** If the person gave a start date or deadline, work from it. If not, ask once. If they still don't say, write "start + N weeks" and flag the missing date in "Open inputs".
- **Regulated products can't be faked.** In payments, lending, savings, investments, crypto and insurance, a fake-door or smoke test can itself be a financial promotion, a credit offer or taking client money. Prefer tests that sell nothing: a waitlist clearly marked "not available yet", interviews, concierge tests on existing permissions, or partner conversations. Say when a test needs compliance sign-off before it runs. This is not legal advice.
- **One page: aim for 400 words, never more than 500**, from the title line to the decision line, table included. Count before you answer; if it's over 400, cut. Use the length limits in the template below.
- **The memo is the whole answer.** No preamble before it and no commentary after it. Anything you'd add goes in "Open inputs" or the decision line.

## Method

### 1. State the bet
One sentence: **for whom**, **what changes for them**, and **what we get** (revenue, retention, cost). If it takes more than one sentence, the idea is two bets: split them and write the memo for one.

### 2. List the assumptions, then pick the riskiest
List what has to be true, under five headings. Fintech adds the last two:

- **Desirability:** they have the problem and will change behaviour to fix it.
- **Viability:** the unit economics work at a plausible scale.
- **Feasibility:** we can build and run it.
- **Permission:** we're allowed to offer it (our licences and permissions, the partner bank's or provider's, and the rules in each country).
- **Loss:** fraud, credit and operational losses stay within what the economics can carry.

Rate each assumption on **impact if wrong** and **how little we know**. The riskiest is high on both. Pick one. If permission is uncertain, it usually comes first: nothing else matters if we can't offer it.

### 3. Design the cheapest falsifying test
The test must be able to say **no**. For the riskiest assumption, give:

- **Test:** what we do, with whom, for how long.
- **Signal:** the one metric we read, and where it comes from.
- **Cost:** people, time and money, from the inputs given.
- **Why this test and not a bigger one:** what a larger test would add.

### 4. Write kill criteria
Two or three, each `metric · threshold · date`, marked `proposed`. Name the **decision owner** (a role if no name was given) and what happens on each outcome: continue, change the bet, or stop.

### 5. Run a pre-mortem
It's 12 months from now and the bet failed. Give the three most likely reasons, each with an **early warning** we'd see in the first weeks. At least one reason comes from the permission or loss headings.

## Output

    # Bet memo: <name>
    **Owner:** <role or name> · **Test date:** <date> · **Status:** draft

    ## The bet                  one sentence
    ## Riskiest assumption      two sentences, then a table of at most five rows
    ## Cheapest falsifying test four labelled lines: test, signal, cost, why not bigger
    ## Kill criteria (proposed) two or three one-line criteria, then the owner line
    ## Pre-mortem               three reasons, one or two lines each, with the early warning
    ## Open inputs              at most four bullets

End with one line: what the owner needs to decide, and by when.
