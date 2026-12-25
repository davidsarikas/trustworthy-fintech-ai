# Claude Code test 1, round 4

*Round 4, after the stop-number step was added (commit `4bf0180`). Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, plugin installed from a local copy in a separate config folder. One run. Fictional company. Educational, not legal, compliance or financial advice.*

**Prompt:** We're thinking about adding a round-up savings pot to our payments app. Write a bet memo.

**Allowed tools:** Skill and `python3`; 1 other calls refused, including attempts to save a draft to count its words.

**Cost, time and length:** $0.2442, 82.0 s, 476 words.

**Verdict:** **Pass.** No invented market figures; flags the missing date and the four missing payback inputs; kill criteria proposed, with its own 50% cut-off marked as an assumption. Weakness: "three months later" is its own figure.

---

# Bet memo: Round-up savings pot
**Owner:** Product lead, payments · **Test date:** start + 6 weeks (confirm) · **Status:** draft

## The bet
For card users who spend often and save nothing, rounding each purchase up into a separate pot builds a balance they wouldn't otherwise have, and gives us a reason they keep spending on our card.

## What it has to beat
No stop number yet. Break-even share = (cost + running × months) / (value × months) / reach. Missing: build cost, reach, value per active user per month after direct costs, payback window. Threshold set once those four land; don't start the test before then.

## Riskiest assumption
Round-ups earn almost nothing directly, so the bet rests on users leaving money in the pot. Switching it on is easy to get; balance that stays is the part we have no evidence for.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| Users leave round-ups in the pot for months | High | High ← riskiest |
| Pot lifts card spend or retention enough to pay back | High | Medium |
| Pot sits inside existing permissions, no yield | High | Low — answerable in a day |
| Sweep and reconciliation hold at volume | Medium | Low |

## Cheapest falsifying test
- **Test:** 4 weeks, ~30 active card users. Concierge pot — manual ledger split on existing permissions, weekly transfers run by ops. Alongside it, an in-app card marked "not available yet" for stated demand.
- **Signal:** share still holding their full pot balance at week 4 (ops ledger); waitlist join rate (in-app event).
- **Cost:** ops time, one engineer for the waitlist card, no build. Day rate needed to price it.
- **Why not bigger:** a build tells us the same retention fact three months later, after spending the money we're protecting.

## Kill criteria (proposed)
- Waitlist join rate · below break-even share · test date — pending the four inputs
- Full pot balance held at week 4 · below 50% of participants `[ASSUMPTION: no benchmark given]` · test date
- Compliance confirms pot needs no new permission and pays no yield · yes · week 1

Owner: Product lead, payments. Pass → scope build. Demand strong, balance weak → switch to a goal-based locked pot. Both weak → stop.

## Pre-mortem
- **Pot becomes a buffer.** Money lands, users spend it back within weeks, no balance builds. *Warning:* withdrawals in the first fortnight.
- **Permission creep.** "Savings" wording or any yield makes it a deposit product needing a partner bank. *Warning:* compliance asks us to rename it in week one.
- **Round-ups push spend away.** Users feeling the drain move spend to another card. *Warning:* participant card volume falls against their own baseline.

## Open inputs
- Cost, reach, value per active user, payback window — all four needed for the stop number.
- Start date; test date above assumes start + 6 weeks.
- Engineer and ops day rate.
- Current e-money permissions, and whether the pot pays anything.

**Decision:** Product lead supplies the four inputs and confirms thresholds, or kills the bet before the test runs — by the start of test week.
