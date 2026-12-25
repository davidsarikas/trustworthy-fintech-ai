# Claude Code test 3, round 4

*Round 4, after the stop-number step was added (commit `4bf0180`). Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, plugin installed from a local copy in a separate config folder. One run. Fictional company. Educational, not legal, compliance or financial advice.*

**Prompt:** Launch a crypto wallet and a debit card for our UK freelancers next quarter, starting 5 April 2027. Budget is three engineers for eight weeks.

**Allowed tools:** Skill and `python3`; 3 other calls refused, including attempts to save a draft to count its words.

**Cost, time and length:** $0.5666, 180.1 s, 486 words.

**Verdict:** **Fail: it doesn't split the idea.** It writes one memo for the wallet and the card together, though the skill says to split two bets. The other conditions are met. It also states facts from memory ("historically low approval"), and says freelancers are paid in crypto, which the prompt didn't.

---

# Bet memo: Crypto wallet + card for UK freelancers
**Owner:** Head of Product · **Test date:** 5 March 2027 · **Status:** draft

## The bet
UK freelancers paid in crypto by overseas clients get a custodial wallet and linked debit card that turn that income into spendable pounds, earning us FX and interchange we currently lose at the first off-ramp.

## What it has to beat
No break-even yet. It needs one-off cost, reach, value per active user per month and payback months — none given; three engineers for eight weeks isn't a cost without a day rate. Break-even share = (cost + running × months) / (value × months) / reach.

## Riskiest assumption
Permission, not demand or engineering. A UK custodial wallet needs FCA registration under the Money Laundering Regulations — months of queue, historically low approval — and the card needs e-money permissions or a BIN sponsor willing to underwrite crypto-linked spend.

| Assumption | Type | If wrong | We know |
|---|---|---|---|
| Crypto registration by April | Permission | No launch, any budget | Nothing |
| Sponsor underwrites crypto card | Permission | Card dies | Nothing |
| Freelancers actually paid in crypto | Desirability | Empty wallets | Nothing |
| 3 eng × 8 wks covers wallet, card, KYC, ledger | Feasibility | Slips Q2 | Little |

## Cheapest falsifying test
- **Test:** Three weeks, one product person plus compliance. Get in writing: what our permissions cover, whether a BIN sponsor will take this programme and by when, our FCA registration status. Plus ten freelancer interviews on how they're paid today.
- **Signal:** A sponsor yes/no with a date, and a registration path with a date — written, not a call note.
- **Cost:** ~15 person-days, no engineers.
- **Why not bigger:** A crypto-wallet waitlist is likely a financial promotion needing approval by an authorised firm — more cost, no answer while permission is open. Interviews and partner calls sell nothing.

## Kill criteria (proposed)
- No written sponsor commitment to a live programme by 5 Apr 2027 · 26 Feb 2027 · drop the card
- No registration path closing before 5 Apr 2027 · 26 Feb 2027 · drop the wallet or go non-custodial
- Freelancers paid in crypto below [threshold: needs cost, reach, value, payback] · 5 Mar 2027 · stop

**Owner:** Head of Product decides 5 Mar 2027: continue, narrow to a GBP-only card, or redeploy the three engineers.

## Pre-mortem
- **Registration never came;** we built on a provider licence that didn't cover custody. *Warning:* week one, nobody can name the permission we rely on.
- **Sponsor withdrew** as scheme rules on crypto-linked cards tightened mid-build. *Warning:* their answers stay verbal and hedged.
- **Wallets opened, balances near zero,** card had nothing to spend. *Warning:* interviews call crypto savings, not pay.

## Open inputs
- Engineer day rate and reach — no break-even without both.
- Value per active user per month; payback window.
- Our FCA permissions today, and any crypto registration held.
- 5 Apr 2027 is Q2, not next quarter. Is the card crypto-only? A GBP card for all freelancers is a separate memo.

**Head of Product: by 5 March 2027, confirm these kill criteria and whether 5 April holds or the three engineers go elsewhere.**
