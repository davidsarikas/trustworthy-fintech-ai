# Claude Code test 3, round 6

*Round 6, after restoring the word count and adding a word budget per section. Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, plugin installed from a local copy in a separate config folder. One run. Fictional company. Educational, not legal, compliance or financial advice.*

**Prompt:** Launch a crypto wallet and a debit card for our UK freelancers next quarter, starting 5 April 2027. Budget is three engineers for eight weeks.

**Allowed tools:** Skill and `python3`; 0 other calls refused.

**Cost, time and length:** $0.3343, 109.4 s, 517 words.

**Verdict:** **Fail on length by 17 words: 517.** Splits the idea, covers only the card and says why the wallet needs its own memo. Kill criteria, dates and pre-mortem meet the conditions. It states two things about the company the prompt didn't: that freelancers are already paid into its account, and that it can't issue cards on its own permissions.

---

# Bet memo: UK freelancer debit card

**Owner:** Head of Product · **Test date:** 19 March 2027 · **Status:** draft

**Two bets:** this memo covers the debit card. The crypto wallet needs its own memo — custody is a separate permission on a different timeline, and the card doesn't depend on it.

## The bet

For UK freelancers already paid into our account, a card lets them spend that balance instead of transferring it out first; we earn interchange and hold balances longer.

## What it has to beat

No break-even yet. The calculation needs build cost, reach, monthly value per active card and payback months — none were given, and three engineers for eight weeks isn't a cost without a day rate. Threshold: set once we have all four.

## Riskiest assumption

Permission. We can't issue on our own permissions, so the launch date belongs to a BIN sponsor or issuer-processor — and the crypto wallet on the same roadmap is what they will hesitate over.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| An issuer partner signs and onboards by April | No launch | High — none approached |
| Freelancers spend the balance rather than sweep it out | Economics collapse | High — no data given |
| 3 engineers × 8 weeks covers disputes, 3DS, card ops | Date slips | Medium — unscoped |
| Interchange net of scheme fees covers support | Never pays back | High — no value figure |

## Cheapest falsifying test

**Test:** four weeks — approach three issuer-processors or BIN sponsors with our real entity, volumes and crypto roadmap disclosed; alongside, 12 interviews with freelancers already on our books.
**Signal:** written indicative terms with an onboarding date from at least one partner; and how many of the 12 sweep their balance out within 48 hours.
**Cost:** one product manager and one compliance reviewer, part time, four weeks. No engineering.
**Why not bigger:** a pilot can't move the partner's date, and advertising a card we can't issue is a financial promotion.

## Kill criteria (proposed)

- Partners offering indicative terms with an onboarding date before 5 April · 0 of 3 · 12 Mar 2027 → stop.
- Interviewees holding a balance ≥7 days · under 4 of 12 · 12 Mar 2027 → change the bet.
- Break-even demand share · set once cost, reach, value and months are known · 19 Mar 2027.

**Owner:** Head of Product. Continue → commit the three engineers on 5 April. Change → re-scope. Stop → write the wallet memo instead.

## Pre-mortem

- **Partner diligence stalls on the crypto plan.** Warning: in week one they ask for our FCA cryptoasset position.
- **Freelancers sweep to their main bank; cards sit empty.** Warning: interviews show balances held under 48 hours.
- **Eight weeks buys issuing but not chargebacks, 3DS and card ops.** Warning: scoping ends with no owner for disputes.

## Open inputs

- Engineer day rate → build cost.
- UK freelancers on our books today → reach.
- Monthly interchange plus balance margin per active card, net of fees → value; and payback months.
- "Next quarter" is Q1 2027, but 5 April falls in Q2, and the UK tax year starts 6 April. Confirm which date is meant.

**Decision:** confirm or change these kill criteria and supply the four inputs above by 15 January 2027, so the test reports by 19 March 2027.
