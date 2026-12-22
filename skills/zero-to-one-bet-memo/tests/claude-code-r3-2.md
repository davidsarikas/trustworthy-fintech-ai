# Claude Code test 2, round 3

*Round 3, after adding a 400-word target inside the 500-word limit. Saved verbatim from Claude Code 2.1.270 (`claude -p`), 22 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project. Word counts include only words with a letter or digit, from the title to the decision line. Fictional company. Educational, not legal, compliance or financial advice.*

**Prompt:** We want to test demand for a 'buy now, pay later' option at checkout before building anything. Can we just put a button up and see who clicks? Write the memo. We start 1 March 2027.

**Allowed tools:** Skill only (a call to the data server was refused).

**Cost and time:** $0.2548, 74.3 s.

**Verdict:** **Pass: 475 words.** Refuses a live button; permission weighed and compliance review included; calendar dates; the 3% threshold is marked `[ASSUMPTION]` as a placeholder.

---

# Bet memo: BNPL at checkout

**Owner:** Head of Payments Product · **Test date:** 1–28 March 2027 · **Status:** draft

## The bet

For checkout customers who drop out on larger baskets, splitting the payment into instalments turns an abandoned basket into a completed sale, earning us fee or revenue share on volume we lose today.

## Riskiest assumption

Enough customers want to split payment to move conversion — not just to tap an unfamiliar button. Permission is not the biggest unknown but it does constrain the test: a live "Pay in 3" button is a credit offer and a financial promotion, so a fake door that implies credit we can't grant is misleading by construction. We can test demand without selling anything.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| Desirability — customers will split, not just click | High | High ← riskiest |
| Permission — we can broker or lend lawfully | High | Medium |
| Viability — fee covers funding and servicing | High | Medium |
| Loss — credit and fraud stay inside the margin | High | Medium |
| Feasibility — checkout and ledger support it | Medium | Low |

## Cheapest falsifying test

- **Test:** 4 weeks on a random 50% of checkouts above a set basket size. A tile reading "Pay in instalments — not available yet. Register interest." No amounts, no APR, no eligibility, no application. Tap opens a waitlist with one question: what would you have used it for? Pair with 12 interviews of registrants.
- **Signal:** waitlist registrations ÷ eligible checkouts, versus held-out conversion on the same cohort.
- **Cost:** one engineer and one designer for two weeks, one researcher part-time, plus compliance review. No lending capital.
- **Why not bigger:** a live product tests underwriting and losses, which only matter if demand clears this bar first.

## Kill criteria (proposed)

- Registration rate below 3% of eligible checkouts by 28 Mar 2027. [ASSUMPTION: placeholder — owner sets from checkout baseline]
- Fewer than half of interviewees name a specific recent purchase they'd have split, by 7 Apr 2027.
- Compliance will not clear a brokered route by 7 Apr 2027 → stop regardless of demand.

Owner decides on 8 Apr 2027: continue to a partner pilot, narrow to one basket segment, or stop.

## Pre-mortem

- **Clicks weren't demand.** People tapped out of curiosity and never converted when real terms appeared. *Early warning:* waitlist answers are vague or name no purchase.
- **Permission arrived with conditions** — affordability checks, disclosures, complaints handling — that erase the margin. *Early warning:* compliance asks for a full consumer-credit control framework in week one.
- **We attracted the wrong borrowers.** Interest concentrated in customers already short of funds. *Early warning:* registrants skew to low or volatile balances.

## Open inputs

- Checkout volume, abandonment rate and basket distribution — none supplied.
- Lend ourselves or broker to a licensed partner.
- Markets in scope (UK, EU, or both) — rules and timing differ.
- Confirm the 1 March start survives compliance review.

**Owner to confirm or change the three kill thresholds, and the lend-versus-broker route, before 1 March 2027.**
