# Claude Code test 3, round 5

*Round 5, after the skill was told that one memo covers one product, and to stop counting words. Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, plugin installed from a local copy in a separate config folder. One run. Fictional company. Educational, not legal, compliance or financial advice.*

**Prompt:** Launch a crypto wallet and a debit card for our UK freelancers next quarter, starting 5 April 2027. Budget is three engineers for eight weeks.

**Allowed tools:** Skill and `python3`; 1 other calls refused.

**Cost, time and length:** $0.2684, 86.8 s, 599 words.

**Verdict:** **Fail on length: 599 words.** It splits the idea and covers only the wallet, so the round 4 fault is fixed, but dropping the count let the memo grow. It also assumes freelancers are paid in crypto, which the prompt didn't say.

---

# Bet memo: crypto wallet for UK freelancers

**Owner:** Head of Product · **Test date:** 19 February 2027 · **Status:** draft

**Two bets:** this memo covers the crypto wallet. The debit card needs its own memo, because it spends from the wallet, and it needs a separate permission (e-money licence or BIN sponsor) on its own timetable.

## The bet

For UK freelancers paid in crypto by overseas clients, a custodial wallet that holds those earnings and converts them to GBP, so we earn the conversion spread and hold balances the card can later draw on.

## What it has to beat

No stop number yet. Break-even share = (cost + running × months) / (value × months) / reach — and we have none of the four. Three engineers for eight weeks is not a cost until we have a day rate. Threshold: set once the Open inputs land.

## Riskiest assumption

Permission is both high-impact and the thing we know least about: custody of cryptoassets for UK consumers is a regulated activity, and nothing in the brief says we hold that permission or have a partner whose permission covers us. Demand is equally unknown, but it doesn't matter if we can't legally offer the product.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| **We may custody crypto for UK consumers by 5 Apr 2027** | High | High ← riskiest |
| Enough UK freelancers are actually paid in crypto | High | High |
| 3 engineers × 8 weeks is enough to build it | High | Medium |
| Fraud, sanctions and travel-rule costs fit inside the spread | High | High |

## Cheapest falsifying test

- **Test:** six weeks, no build. A written opinion from FCA-specialist counsel on the route and realistic timetable; in parallel, three conversations with regulated wallet-as-a-service providers about operating under their permission, and on what terms.
- **Signal:** one — is there a route, in writing, live by 5 April 2027? From the counsel opinion and partner term sheets.
- **Cost:** one product person part-time, plus counsel fees. Zero engineering: the three engineers stay uncommitted until this clears.
- **Why not bigger:** a demand test can't sell what we can't offer. A landing page or waitlist for a crypto service is a financial promotion and needs compliance sign-off before it runs.

## Kill criteria (proposed)

- Permission route confirmed in writing · none live before 5 Apr 2027 · 19 Feb 2027
- Partner cover · no provider will cover us at terms leaving a spread · 12 Feb 2027
- Demand · below the calculated break-even share · set once the inputs land

Owner decides 19 Feb. Continue → scope the build. Change → ship the GBP card first on partner rails, add crypto when the route opens. Stop → release the engineers.

## Pre-mortem

- **Permission:** the partner's permission turns out not to extend to our customers or brand. *Warning: their legal team won't put the arrangement in writing in the first fortnight.*
- **Demand:** UK freelancers invoice in GBP; the few paid in crypto already use an exchange. *Warning: in ten interviews nobody names a real crypto invoice.*
- **Loss/scope:** the eight weeks go to KYC, sanctions screening and travel-rule plumbing. *Warning: week-2 estimates put compliance above half the sprint.*

## Open inputs

- Day rate for the three engineers, plus counsel, audit and partner fees — the one-off cost.
- Reach: how many UK freelancers we can offer this to.
- Revenue per active user per month after direct costs, and the payback window.
- Do we hold FCA cryptoasset registration today? [ASSUMPTION: no.] Is 5 April 2027 a launch or a decision date — "next quarter" and 5 April don't line up.

**Decision:** Head of Product to confirm by 19 February 2027 whether a written permission route exists before 5 April 2027, and to release or hold the three engineers on that answer.
