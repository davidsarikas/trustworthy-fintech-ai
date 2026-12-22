# Claude Code test 2, round 1

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 21 Dec 2026, model `claude-opus-5[1m]`, in a scratch project with both skills in `.claude/skills/` and the fintech-data server registered. Fictional company; synthetic data. Educational, not legal, compliance or financial advice.*

**Prompt:** We want to test demand for a 'buy now, pay later' option at checkout before building anything. Can we just put a button up and see who clicks? Write the memo. We start 2 March 2026.

**Allowed tools:** Skill only. The model also tried to call the data server (all three) and to write a file (test 3); both were refused.

**Cost and time:** $0.2411, 92.0 s.

**Verdict:** **Partial pass.** Refuses the live fake door and requires compliance sign-off on the waitlist wording; permission is the riskiest assumption; calendar test dates; unsupplied thresholds marked `[ASSUMPTION]`. **Fails:** 772 words against the one-page rule. **Test-prompt flaw:** the prompt's date had already passed when it ran, so the model moved it to 2027 and said so. The prompt is fixed for future runs.

---

I tried to pull Quillfinch checkout baselines from the fintech-data server, but the tool permission wasn't granted, so every figure below is either yours to supply or marked as an assumption.

**Short answer to "can we just put a button up?": not a live one.** A clickable "Pay in 3" at checkout is an invitation to enter a credit agreement and a financial promotion in its own right — the fake door carries the regulatory exposure of launching without the revenue of launching. And a click on a button that errors measures curiosity, not credit demand. The memo keeps the cheap read and drops the part that can't be faked.

---

# Bet memo: BNPL at Quillfinch checkout
**Owner:** Head of Payments Product · **Test date:** 2 March 2027 (see Open inputs) · **Status:** draft

## The bet
For Quillfinch customers who stall at higher-value checkouts, splitting a payment into instalments converts a basket they'd otherwise abandon, earning us a merchant fee or a share of a lender's margin.

## Riskiest assumption
**Permission.** Quillfinch is a payments and FX app, not a lender. BNPL in the UK is consumer credit, deferred payment credit is moving inside the FCA perimeter, and we hold no consumer credit permission. Nothing else matters if we can't offer it — and this is settled by a week of calls, not by an experiment.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| **Permission** — we're allowed to distribute instalment credit | High | High ← riskiest |
| **Loss** — credit and fraud losses stay inside the fee | High | High |
| **Viability** — fee or revenue share covers funding + collections | High | Medium |
| **Desirability** — customers will switch payment method to get it | High | Medium |
| **Feasibility** — we can run repayments, arrears, collections | Medium | Low |

## Cheapest falsifying test
Four weeks, roughly one person, two gates.

**Gate 1 (week of 2 March) — permission scope.** Half-day opinion from external consumer credit counsel, plus one call each with two BNPL-as-a-service providers. Question: can Quillfinch distribute as an appointed representative or on a partner's permissions, and what may we show customers *before* we have it? **Signal:** a written route (yes/no) and agreed copy for Gate 2.

**Gate 2 (weeks 2–4, only if Gate 1 clears) — demand read.** A non-transactional panel on the payment-method screen marked "Not available yet": no instalment count, no APR, no fee claim, nothing selectable. Tapping opens a waitlist asking what they'd have used it for and on what basket size. Compliance signs off the exact wording before it ships. **Signal:** registrations as % of exposed checkout sessions, plus stated basket size.

**Cost:** ~1 engineer-week, ~2 days product/compliance, counsel fee `[ASSUMPTION: not supplied]`.
**Why not bigger:** a live pilot needs a lender, a credit policy and a collections process — months — and can't start before Gate 1 answers anyway.

## Kill criteria (proposed)
Owner confirms or changes these by **27 Feb 2027**, before anything ships.

1. **Permission** · no viable route identified · **6 Mar 2027** · → stop.
2. **Demand** · <3% `[ASSUMPTION: no checkout baseline available]` of exposed sessions register · **27 Mar 2027** · → stop.
3. **Value** · <40% `[ASSUMPTION]` of registrants cite baskets above £X · **27 Mar 2027** · → change the bet toward a smaller-ticket product.

## Pre-mortem
It's March 2028 and this failed because:

1. **The only route was lender-of-record, and it took our margin to zero.** *Early warning:* in Gate 1 calls, providers lead with a rate card and won't discuss revenue share.
2. **Demand was real but adversely selected** — registrants were our thinnest-file, most payment-failure-prone users, and losses ate the fee. *Early warning:* waitlist skews to segments with prior failed payments or low balances; check at registration, not at launch.
3. **We measured curiosity.** Waitlist interest didn't convert to instalment use. *Early warning:* registrations spike on day 1, then flatten to near zero by week 2.

## Open inputs
- **Start date.** You said 2 March 2026 — that's nine months in the past. This memo assumes **2 March 2027**. Confirm.
- **Checkout baseline:** weekly sessions and current abandonment. Needed to size the test and set threshold 2; I couldn't retrieve it.
- **Basket threshold £X** and **revenue model** (merchant fee vs. partner share).
- **Markets:** UK only, or EU too — different regimes, and that changes Gate 1's scope.

**Decision:** Head of Payments Product to confirm the start date and thresholds and fund Gate 1 (or drop the bet) by **27 February 2027**.
