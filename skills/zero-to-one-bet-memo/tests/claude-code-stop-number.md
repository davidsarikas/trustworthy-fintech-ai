# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, with the plugin installed from a local copy of the repo in a separate config folder. All figures are made up. Fictional. Educational, not legal, compliance or financial advice.*

**Prompt:** We want to offer our UK small-business customers instant invoice payouts for a fee. About 4,000 of them could use it. It would cost us £60,000 to build and each active user would be worth about £25 a month after costs. It has to pay back in 12 months. We think about 30% of people who say yes would really use it, and we can talk to about 60 customers a week. We start on 11 January 2027. Write the bet memo.

**Cost, time and length:** $0.11, 40 s, 483 words.

**Verdict: useful, with faults.** It ran `stop_number.py` and used the calculated 16.7% threshold, sample of 77 and break-even. **Faults:** the 70% permission cut-off and the "90+ days" example are its own, not from the prompt or a script. An earlier run used the start date as the test date and invented a "30–60 days" wait; the skill was changed and this is the re-run.

---

# Bet memo: Instant invoice payouts (UK SMB)

**Owner:** Head of SMB Product · **Test date:** 29 January 2027 · **Status:** draft

## The bet
For UK small businesses waiting on invoices, we pay out instantly for a fee, and we earn £25 a month per active user after costs.

## What it has to beat
Break-even is 200 active users — 5% of the 4,000 we could reach — to earn back £60,000 in 12 months. With 30% of people who say yes going on to use it, **stop below 16.7% saying yes**. That assumes everyone starts on day one and stays, so the real bar is higher.

## Riskiest assumption
We assume we may offer this to our customer base as it stands. An advance against receivables may be regulated credit for sole traders and partnerships, and we don't know what share of the 4,000 are unincorporated or who funds the float.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| Permission: we can offer advances to our actual mix | High | High |
| Loss: unpaid invoices stay inside £25/user | High | High |
| Desirability: ≥16.7% say yes | High | Medium |
| Feasibility: payout rails and build at £60k | Medium | Low |

## Cheapest falsifying test
- **Test:** two weeks, 11–22 Jan. Compliance and external counsel desk check on our permissions against a pulled sample of the 4,000 by legal entity type; one funding partner conversation on who carries the advance. In parallel, 60 customer interviews a week (77 needed) describing the product, selling nothing.
- **Signal:** a written yes/no on whether we can offer this to each entity type under current permissions, plus the share of interviewees asking to be on a waitlist marked "not available yet".
- **Cost:** two weeks of one product person, compliance time, counsel fee [ASSUMPTION: not given].
- **Why not bigger:** a pilot can't start before this answer, and would need compliance sign-off anyway.

## Kill criteria (proposed)
- Permission · no clear yes for ≥70% of the base · 22 Jan 2027
- Demand · below 16.7% of 77 say yes · 26 Jan 2027 — below that we can't earn £60k back in a year
- Loss · partner won't fund the float at a rate leaving £25/user · 26 Jan 2027

Owner decides: clear on all three, build; permission narrow but demand strong, re-scope to incorporated only; demand below threshold, stop.

## Pre-mortem
- **Permission narrows the market.** Half the base is unincorporated, so reach halves and break-even rises to 10%. *Early warning:* entity mix in the week-one sample.
- **Invoices don't get paid.** Advance losses eat the £25. *Early warning:* interviewees citing debtors who pay 90+ days late.
- **Yes isn't use.** People like it but keep waiting rather than pay the fee. *Early warning:* interviewees who won't name a fee they'd pay.

## Open inputs
- Does £25 already carry cost of capital and bad debt?
- Entity-type split of the 4,000.
- Counsel and compliance cost.
- Named decision owner.

**Decision:** by 29 January 2027, the owner confirms these thresholds before 11 January and then calls build, re-scope, or stop.
