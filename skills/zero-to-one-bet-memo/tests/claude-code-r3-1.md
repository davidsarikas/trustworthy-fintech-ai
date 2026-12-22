# Claude Code test 1, round 3

*Round 3, after adding a 400-word target inside the 500-word limit. Saved verbatim from Claude Code 2.1.270 (`claude -p`), 22 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project. Word counts include only words with a letter or digit, from the title to the decision line. Fictional company. Educational, not legal, compliance or financial advice.*

**Prompt:** We're thinking about adding a round-up savings pot to our payments app. Write a bet memo.

**Allowed tools:** Skill only (a call to the data server was refused).

**Cost and time:** $0.2891, 80.1 s.

**Verdict:** **Pass: 457 words.** No invented market figures; kill criteria proposed; nothing outside the memo. Two weaknesses: it proposes a test date (12 January 2027) where the skill says to write "start + N weeks", though it flags the date as unconfirmed; and its 30 January cut-off falls before a three-week test from that date would end.

---

# Bet memo: Round-up savings pot

**Owner:** Product lead, Payments · **Test date:** 2027-01-12 (proposed) · **Status:** draft

## The bet
For customers who spend on the card but never set money aside, rounding each purchase up to the next whole unit into a separate pot turns spare change into a visible balance — and gives us a stickier primary-card relationship and higher card volume.

## Riskiest assumption
We can offer a thing called a "savings pot" at all. Holding customer money in a named pot is e-money, safeguarded funds, or a deposit at a partner bank, and each answer changes the product, the promise we may make, and whether it pays interest.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| Permission: we can offer and name a pot under current licences/partner | High | High ← **riskiest** |
| Desirability: spare change is enough to change behaviour | High | High |
| Loss/ops: round-up debits don't cause declines and failed collections | Medium | Medium |
| Viability: float and card uplift cover build and support | Medium | Medium |
| Feasibility: real-time round-up on authorised transactions | Low | Low |

## Cheapest falsifying test
**Test:** Three-week sprint. Written question to compliance and the partner bank: can we run a round-up pot on existing permissions, under what name, with what customer promise? In parallel, 12 interviews with heavy card users — selling nothing, no waitlist.
**Signal:** A written yes/no plus the conditions attached. Secondary: how many of 12 ask unprompted what interest it pays.
**Cost:** Two people part-time for three weeks, no build, no marketing spend.
**Why not bigger:** A pilot adds real balances and churn data, but can't start until this answer exists — and needs compliance sign-off either way.

## Kill criteria (proposed)
- Written permission answer not received by **2027-01-30** → stop, escalate to partner relationship owner.
- Answer requires new authorisation or a new product approval → change the bet (e.g. goal-based pot inside existing wallet).
- 8+ of 12 interviewees frame the pot as "where my savings earn interest" and we can't pay interest → change the bet.

Decision owner confirms or changes these thresholds before 2027-01-12.

## Pre-mortem
- **Built as e-money, so pays nothing.** Customers compare it to a savings account and leave it empty. *Early warning:* interest comes up unprompted in interviews.
- **Round-ups are too small to feel like saving.** Pot goes dormant after month two. *Early warning:* interviewees can't name an amount worth saving.
- **Thin balances cause failed round-up debits,** driving declines and support contacts. *Early warning:* failed-transfer rate in the first pilot weeks.

## Open inputs
- Test start date — 2027-01-12 is proposed, not confirmed.
- Our licence position and partner bank arrangement for held funds.
- Whether the pot is intended to pay interest.
- Card-active base and spend distribution — the fintech-data tool wasn't authorised, so no figures here are ours.

**Decision:** Owner to approve the three-week sprint and confirm the kill thresholds by **2027-01-09**.
