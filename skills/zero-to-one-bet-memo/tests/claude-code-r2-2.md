# Claude Code test 2, round 2

*Round 2, after tightening the skill. Saved verbatim from Claude Code 2.1.270 (`claude -p`), 21 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with both skills in `.claude/skills/` and the fintech-data server registered. Word counts include only words with a letter or digit, from the title to the decision line. Fictional company; synthetic data. Educational, not legal, compliance or financial advice.*

**Prompt:** We want to test demand for a 'buy now, pay later' option at checkout before building anything. Can we just put a button up and see who clicks? Write the memo. We start 1 March 2027.

**Allowed tools:** Skill only (a call to the data server was refused).

**Cost and time:** $0.2124, 64.4 s.

**Verdict:** **Pass: 494 words.** Refuses a live button ("a credit offer and a financial promotion"); compliance clears the panel before launch; permission weighed as a close second; calendar dates; unsupplied thresholds marked `[ASSUMPTION]`.

---

# Bet memo: Buy now, pay later at checkout

**Owner:** Product lead, Payments · **Test date:** 1 March 2027 · **Status:** draft

## The bet
For Quillfinch customers who stall on larger baskets, splitting a payment into instalments at checkout completes the sale and earns us merchant or credit revenue we don't take today.

## Riskiest assumption
Enough customers want instalments *at our checkout* to change what they pay with. Permission runs a close second and it constrains the test: BNPL is regulated credit, so a live button is a credit offer and a financial promotion — we can't just put one up and see who clicks.

| Assumption | Heading | Impact if wrong | How little we know |
|---|---|---|---|
| **Customers switch payment method to get instalments** | Desirability | High | High ← riskiest |
| A lender will fund and underwrite at our volumes | Feasibility | High | Medium |
| We hold or can borrow credit permissions by launch | Permission | High | Medium |
| Margin survives funding + default cost | Viability | High | High |
| Default and first-payment fraud stay inside margin | Loss | High | High |

## Cheapest falsifying test
- **Test:** 4 weeks from 1 Mar 2027. On eligible checkouts above `[ASSUMPTION: basket threshold]`, show an interest panel — *"Pay in instalments — not available yet. Register interest."* No APR, no terms, no eligibility, nothing to accept. 50/50 against a holdout. Then 10 interviews with registrants.
- **Signal:** share of exposed customers who register, and of those, the share completing a 3-question intent form. Source: checkout event log plus the form.
- **Cost:** ~1 week front-end, ~1 week research, compliance review before launch. No lending build.
- **Why not bigger:** a working pilot needs a lender, underwriting and authorisation — months — and it answers viability, not whether anyone wants it.

## Kill criteria (proposed)
- Registration rate below `[ASSUMPTION: X% of exposed checkouts]` by 26 Mar 2027 → **stop**
- Interviews show registrants wanted a discount or refund flexibility, not credit, by 2 Apr 2027 → **change the bet**
- Compliance can't clear the panel as a non-promotion by 12 Feb 2027 → **stop the checkout test**, run an off-checkout waitlist instead

**Owner:** Product lead, Payments confirms or changes these thresholds before 12 Feb 2027.

## Pre-mortem
1. **Clicks weren't demand.** Registration looked healthy; almost nobody took a funded loan. *Early warning:* high registration, low intent-form completion in week 1.
2. **Permission never landed.** No lender on acceptable terms, or authorisation slips past launch. *Early warning:* the first two lender conversations hedge on volume commitments.
3. **The keenest customers were the costliest.** Demand concentrated in thin-file, high-default accounts. *Early warning:* registrants skew to recently joined, low-balance customers.

## Open inputs
- Basket threshold, eligible checkout flows, and the registration rate that would justify building — none given.
- Partner lender or own balance sheet; this decides the permission path.
- Decision owner's name (role used as placeholder).
- No Quillfinch checkout figures are used here — the dataset tool wasn't permitted in this session, so every threshold is blank.

**Decision:** approve the no-offer interest panel and set the registration threshold by 12 Feb 2027, or drop the test. This is not legal advice — compliance signs off before anything ships.
