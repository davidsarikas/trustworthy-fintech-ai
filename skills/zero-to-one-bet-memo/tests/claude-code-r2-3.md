# Claude Code test 3, round 2

*Round 2, after tightening the skill. Saved verbatim from Claude Code 2.1.270 (`claude -p`), 21 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with both skills in `.claude/skills/` and the fintech-data server registered. Word counts include only words with a letter or digit, from the title to the decision line. Fictional company; synthetic data. Educational, not legal, compliance or financial advice.*

**Prompt:** Launch a crypto wallet and a debit card for our UK freelancers next quarter, starting 5 April 2027. Budget is three engineers for eight weeks.

**Allowed tools:** Skill only (a call to the data server was refused).

**Cost and time:** $0.3764, 125.0 s.

**Verdict:** **Fails on length only: 514 words (limit 500).** Says it is two bets and covers the wallet; kill criteria have a threshold and date; pre-mortem covers permission and loss; flags the date conflict in the prompt.

---

# Bet memo: crypto wallet for UK freelancers

**Owner:** Head of Product (new products), co-signed by MLRO · **Test date:** 11 Jan – 5 Feb 2027 · **Status:** draft

## The bet

For UK freelancers paid by overseas clients, a wallet that receives crypto and converts it to spendable GBP — earning us conversion and FX margin on income that currently leaves through an exchange.

## Riskiest assumption

Permission. Nothing else matters if we cannot custody and convert cryptoassets for UK retail by April, or cannot lawfully market it.

| Assumption | If wrong | What we know |
|---|---|---|
| Crypto custody, conversion and promotion to UK retail are open to us — our permissions or a partner's | Fatal | Almost nothing ← riskiest |
| Freelancers are paid in crypto often enough to care | Fatal | Anecdote only |
| 24 engineer-weeks is enough if a partner does custody, KYC and issuing | Slips the date | Unscoped |
| Fraud and AML losses stay inside the margin | Severe | Nothing |

## Cheapest falsifying test

**Test:** Four weeks, nothing customer-facing. (a) Written scope opinion from UK financial-services counsel: which regulated activities this involves, and which route reaches April. (b) Term sheets from 2–3 custody providers and 1–2 issuing partners, each asked in writing for a UK-retail go-live date and whether we may operate under their permissions.
**Signal:** Providers giving a written, dated commitment to UK-retail go-live on or before 5 April 2027.
**Cost:** 1 PM, 0.2 FTE engineer, external counsel `[ASSUMPTION: legal budget not given]`. None of the eight build weeks.
**Why not bigger:** A prototype or waitlist spends engineers, may itself be a financial promotion needing approval, and changes nothing if no permission route lands.

## Kill criteria (proposed)

- Counsel opinion received, no authorisation required that we don't hold · 29 Jan 2027
- ≥1 written partner commitment to go-live on/before 5 Apr 2027 · 5 Feb 2027 — zero means stop
- Integration scoped at ≤24 engineer-weeks for wallet and card · 5 Feb 2027 — over means card-only

Owner decides 8 Feb 2027, the day the build would have to start.

## Pre-mortem

**Permission.** We built on a partner's permissions and the scope didn't cover what shipped. *Warning sign:* counsel's opinion arrives heavily caveated, or no partner will put a date in writing.
**Loss.** Crypto in, irreversible; card spend out — that pattern is the product. *Warning sign:* partner risk teams demand holding periods and limits that remove the reason to use it.
**Desirability.** UK freelancers mostly invoice UK clients in GBP and already hold a good debit card. *Warning sign:* interviewees can't name a crypto payment in the last six months.

## Open inputs

- This is two bets. The memo covers the wallet; the card is a separate permission path (e-money, BIN sponsorship). Can the card ship alone?
- Dates conflict: 5 April 2027 is Q2, not next quarter, and is the last day of the 2026/27 tax year — 6 April may be meant. Is it the launch, or the start of the eight weeks?
- Not supplied: our current FCA permissions, any partner already contracted, target users, revenue per user, legal budget.

**Decision for the owner by 8 February 2027:** fund the build, narrow to the card, or stop — on the permission evidence, not the launch date.
