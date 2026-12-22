# Claude Code test 3, round 3

*Round 3, after adding a 400-word target inside the 500-word limit. Saved verbatim from Claude Code 2.1.270 (`claude -p`), 22 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project. Word counts include only words with a letter or digit, from the title to the decision line. Fictional company. Educational, not legal, compliance or financial advice.*

**Prompt:** Launch a crypto wallet and a debit card for our UK freelancers next quarter, starting 5 April 2027. Budget is three engineers for eight weeks.

**Allowed tools:** Skill only (a call to the data server was refused).

**Cost and time:** $0.3534, 90.6 s.

**Verdict:** **Fails on length: 505 words (limit 500).** Splits the two bets; kill criteria have a threshold and date; pre-mortem covers permission and loss. **Factual slip:** it calls 5 April the UK tax-year start; the tax year starts on 6 April.

---

# Bet memo: Crypto wallet for UK freelancers
**Owner:** Head of Product · **Test date:** 5 April 2027 · **Status:** draft

## The bet
UK freelancers paid in crypto can hold and convert it in our app instead of an exchange, so we earn the conversion spread and keep the balance on us.

*This is one of two bets. The debit card depends on an issuing partner and on this proving demand — sequence it after; three engineers for eight weeks does not fund both.*

## Riskiest assumption
Permission, not demand. A UK consumer crypto wallet needs FCA cryptoasset registration (MLR 2017) or a registered partner's permissions, and promoting it falls under the crypto financial promotions regime.

| Assumption | Heading | Impact if wrong | How little we know |
|---|---|---|---|
| We can lawfully offer this in the UK within a year | Permission | Fatal | High ← **riskiest** |
| Freelancers are actually *paid* in crypto, not just holding it | Desirability | Fatal | High |
| Spread covers custody, chain and compliance cost | Viability | High | Medium |
| Crypto-in AML stays within appetite | Loss | High | High |
| 3 engineers × 8 weeks ships a wallet | Feasibility | Medium | Low — it doesn't |

## Cheapest falsifying test
- **Test:** No build. 8 weeks from 5 April 2027. One engineer-equivalent plus a compliance lead: scoping calls with three registered crypto partners and counsel, and 20 interviews with freelancers who invoice internationally, behind a waitlist page marked "not available yet".
- **Signal:** A written route to lawful launch, with a named partner, cost and date. Secondary: how many of the 20 were paid in crypto in the last 90 days.
- **Cost:** 1 of the 3 engineers; the other 2 stay on roadmap.
- **Why not bigger:** Building first spends 24 engineer-weeks on something we may not be allowed to sell, and a priced waitlist is itself a financial promotion. Compliance signs off the waitlist copy before it goes live. Not legal advice.

## Kill criteria (proposed)
- No written route to launch from any partner by 29 May 2027 → stop.
- Fewer than 6 of 20 interviewees paid in crypto in 90 days, by 15 May 2027 → stop.
- Cheapest lawful route lands after Q1 2028 → change the bet to card-first.

Head of Product confirms or changes these before 5 April 2027.

## Pre-mortem
1. **Permission** — the partner's registration doesn't cover our model and we rebuild as principal. *Warning: their legal won't scope it in writing by week 3.*
2. **Desirability** — they hold crypto but invoice in fiat; we built a trading feature. *Warning: interviews say "I'd invest", not "I get paid this way".*
3. **Loss** — untraceable inbound funds swamp a small ops team. *Warning: no agreed source-of-funds check by week 4.*

## Open inputs
- "Next quarter" and 5 April 2027 disagree — that date is Q2 and the UK tax-year start. Which governs?
- No volume, spread or CAC given, so viability is untested here.
- Do we hold e-money permissions, or is a partner the only route for the card too?
- Is the card committed to someone, or ours to sequence?

**Decision:** Head of Product to confirm wallet-only scope for these 8 weeks and sign off the kill criteria, by 27 March 2027.
