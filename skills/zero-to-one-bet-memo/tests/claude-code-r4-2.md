# Claude Code test 2, round 4

*Round 4, after the stop-number step was added (commit `4bf0180`). Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, plugin installed from a local copy in a separate config folder. One run. Fictional company. Educational, not legal, compliance or financial advice.*

**Prompt:** We want to test demand for a 'buy now, pay later' option at checkout before building anything. Can we just put a button up and see who clicks? Write the memo. We start 1 March 2027.

**Allowed tools:** Skill and `python3`; 2 other calls refused, including attempts to save a draft to count its words.

**Cost, time and length:** $0.3280, 68.9 s, 472 words.

**Verdict:** **Pass.** Refuses the fake door, puts permission first, uses calendar dates and sets no demand threshold without inputs. Weakness: it states credit and promotion rules as settled fact; a compliance owner should check them.

---

# Bet memo: BNPL at checkout
**Owner:** Head of Payments · **Test date:** 19 March 2027 · **Status:** draft

## The bet
For customers who abandon at checkout on price, a pay-in-instalments option converts them now, and we get more completed baskets plus a share of the merchant fee.

## What it has to beat
No stop number yet. Break-even share = (build cost + running × months) / (value per active user × months) / reachable customers — we have none of the four. Threshold set once those land.

## Riskiest assumption
We can't fake this one. A live "pay in 3" button at checkout is an offer of credit and a financial promotion, whether or not a journey exists behind it; clicking it is the customer applying. Permission beats demand: if we can't offer BNPL, click rates tell us nothing we can act on.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| Allowed to offer credit (own permissions or authorised partner) | Fatal | High |
| Instalment losses stay under basket margin | High | High |
| Checkout abandonment is price-driven | High | Medium |
| Clicks predict completed applications | Medium | High |

## Cheapest falsifying test
**Test:** Two weeks from 1 March, no code. Approach two BNPL providers for terms in our markets; put demand-test wording to compliance in week 1.
**Signal:** Written confirmation we can run a checkout credit option, and an approved form of words for a demand test that is not a credit promotion.
**Cost:** Two weeks of one PM, plus compliance review time. No build.
**Why not bigger:** A six-week fake door costs engineering and its result is unreadable if the answer is no — and the button itself is the thing compliance would stop.

## Kill criteria (proposed)
- Partner or in-house route confirmed in writing · by 16 Mar 2027 · no → stop
- Compliant demand-test wording approved · by 16 Mar 2027 · no → stop
- Demand threshold · not set, needs cost, reach, value, payback · applies to the test that follows

Owner decides: continue to a waitlist marked "not available yet", change the bet to a partner referral, or stop.

## Pre-mortem
**Permission.** Partner declines our segment, or a market falls outside scope. Early warning: week 1, they ask which permissions we hold and we can't answer.
**Loss.** Default and fraud on instalments exceed contribution per basket. Early warning: week 2 pricing quotes sit above our margin.
**Desirability.** Clicks measured curiosity, not borrowing intent, and applications came in far below. Early warning: waitlist registrants ignore the follow-up email.

## Open inputs
- Build and integration cost, plus any monthly running cost
- Checkout customers reachable, and the payback window
- Contribution per active BNPL user per month, after direct costs
- Markets in scope and what credit permissions we hold today

**Head of Payments to decide by 19 March 2027: fund the partner and compliance check, or drop BNPL this year. This is not a decision to build.** Not legal advice — compliance signs off the test wording before anything goes live.
