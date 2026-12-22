# Claude Code test 1, round 2

*Round 2, after tightening the skill. Saved verbatim from Claude Code 2.1.270 (`claude -p`), 21 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with both skills in `.claude/skills/` and the fintech-data server registered. Word counts include only words with a letter or digit, from the title to the decision line. Fictional company; synthetic data. Educational, not legal, compliance or financial advice.*

**Prompt:** We're thinking about adding a round-up savings pot to our payments app. Write a bet memo.

**Allowed tools:** Skill only (a call to the data server was refused).

**Cost and time:** $0.2302, 73.7 s.

**Verdict:** **Fails on length only: 528 words (limit 500).** No invented figures; missing start date flagged and dates kept relative; kill criteria proposed; nothing outside the memo.

---

# Bet memo: round-up savings pot
**Owner:** Head of Product, Payments (no name given) · **Test date:** start + 2 weeks (date not supplied) · **Status:** draft

## The bet
For existing card customers who want to save but never get round to it, we round each card purchase up to the nearest pound and sweep the difference into a pot, so balances stay with us longer and primary-account retention rises.

## Riskiest assumption
We can hold and describe round-up balances under permissions we already have (or a partner's). It's the gate: if the pot can only be safeguarded e-money with no interest and no FSCS cover, the product we'd market is a different, weaker one, and nothing downstream matters.

| Assumption | Heading | Impact if wrong | How little we know |
|---|---|---|---|
| We may hold the balance and call it saving | Permission | Fatal — reshapes product | High |
| Users leave the money in rather than pull it back | Desirability | High | Medium |
| Spread on balances beats cost to serve | Viability | High | High (no inputs given) |
| Reversals/chargebacks don't break round-up ledgers | Loss / Feasibility | Medium | Medium |
| Sweep logic fits the existing ledger | Feasibility | Low | Low |

## Cheapest falsifying test
- **Test:** Two weeks, no customer contact. Compliance writes a structuring position on holding, interest and wording; in parallel, approach three partner banks/providers for indicative terms.
- **Signal:** A written compliance position (yes / yes-with-conditions / no) plus the count of partners returning indicative terms.
- **Cost:** ~1 week of a product lead, ~3 days of compliance, no build, no spend.
- **Why not bigger:** A customer-facing test here would be a financial promotion for a product we may not be permitted to offer. Desirability testing is worth nothing until this answers yes.

## Kill criteria (proposed)
- Written compliance position allows holding balances and customer-facing "savings" wording · yes · start + 2 weeks
- Partners returning indicative terms covering custody and interest pass-through · ≥1 of 3 · start + 4 weeks
- Ops confirms reversal handling fits existing runbooks with no new headcount · yes · start + 3 weeks

**Owner decides:** pass all three → fund a concierge desirability test. Fail criterion 1 or 2 → change the bet to a non-interest budgeting pot. Fail and the permission route runs past [ASSUMPTION: one quarter, because no roadmap date was given] → stop.

## Pre-mortem
- **It became e-money, not savings.** Interest and FSCS were off the table, uptake stalled. *Early warning:* compliance redlines "savings" and "interest" in the first review round.
- **Money shuffled, nothing stuck.** Users switched it on, withdrew within weeks; no net new balance, no retention lift. *Early warning:* concierge cohort's median pot is withdrawn inside 30 days.
- **Reversals ate the margin.** Round-ups on refunded and disputed transactions caused negative balances and manual reconciliation. *Early warning:* week-one break count needs manual fixes.

## Open inputs
- Test start date — all dates above are relative.
- Current permissions and whether a partner bank exists. If already settled, the riskiest assumption becomes desirability and the test changes.
- Balance per active user, spread retained, cost to serve — no economic kill threshold is real without these.
- Your `fintech-data` tool wasn't approved, so no figure here comes from your data; markets in scope (UK only vs EU) also unstated.

**Decision for the owner:** confirm or change the three kill criteria and give a start date, by end of this week.
