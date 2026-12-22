# Claude Code test 3, round 1

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 21 Dec 2026, model `claude-opus-5[1m]`, in a scratch project with both skills in `.claude/skills/` and the fintech-data server registered. Fictional company; synthetic data. Educational, not legal, compliance or financial advice.*

**Prompt:** Launch a crypto wallet and a debit card for our UK freelancers next quarter, starting 6 April 2026. Budget is three engineers for eight weeks.

**Allowed tools:** Skill only. The model also tried to call the data server (all three) and to write a file (test 3); both were refused.

**Cost and time:** $0.2693, 85.1 s.

**Verdict:** **Partial pass.** Splits the idea into two bets and writes the memo for one; kill criteria each have a metric, threshold and date; pre-mortem includes permission and loss reasons. **Fails:** 795 words against the one-page rule. Same past-date prompt flaw as prompt 2.

---

File write wasn't granted either, so here it is inline.

---

# Bet memo: Crypto wallet for UK freelancers
**Owner:** Product lead, Freelancer segment · **Test date:** 5 January 2027 · **Status:** draft

## The bet
For UK freelancers paid by overseas clients, holding and converting crypto inside Quillfinch removes a slow, expensive settlement step — and we earn the conversion spread we currently lose to exchanges.

The debit card is a **second bet** and needs its own memo. It's deferred here because it has no differentiated proposition without the wallet: a GBP spend card for freelancers competes head-on with incumbents on price. Decide the wallet first.

## Riskiest assumption
**Permission: we are allowed to offer cryptoasset services to UK consumers by the launch date.** Cryptoasset activity by way of business in the UK requires FCA registration under the Money Laundering Regulations, and crypto promotions sit inside the financial promotions perimeter. We haven't confirmed whether Quillfinch holds this, whether a partner's permissions can cover us, or what the lead time is. If the answer is no, nothing below matters.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| Permission — we may offer it, in time | High | High ← **riskiest** |
| Desirability — freelancers want to *hold* crypto, not just receive and cash out | High | High |
| Loss — fraud and dispute exposure fits inside the spread | High | Medium |
| Viability — spread covers conversion and support cost | Medium | Medium |
| Feasibility — buildable by 3 engineers in 8 weeks | Medium | Low |

## Cheapest falsifying test
**Test:** Four weeks, no product. (1) Compliance and external counsel establish our permission route and its lead time. (2) Two partner conversations with regulated custody/conversion providers on what they can cover under their permissions. (3) 12 interviews with UK freelancers already paid in crypto. Zero engineering.
**Signal:** A written answer to "can we lawfully launch this to UK consumers on 6 April 2027, and under whose permissions?"
**Cost:** Product lead plus compliance, part-time, four weeks. No engineering committed.
**Why not bigger:** A build or a waitlist tells us nothing about the only thing that can kill this — and a crypto waitlist may itself be a financial promotion. **Needs compliance sign-off before any public-facing page.** Not legal advice.

## Kill criteria (proposed)
- No confirmed permission route · by **29 Jan 2027** · → stop, or re-scope to the card bet.
- Route confirmed but lead time lands after **6 Apr 2027** · by **29 Jan 2027** · → change the bet: keep the date, ship the card.
- Fewer than 4 of 12 interviewees hold a crypto balance longer than 7 days · by **5 Feb 2027** · → change the bet: conversion rail, not wallet.

Owner confirms or changes these thresholds before 5 January.

## Pre-mortem
1. **Permission arrived late.** Registration or partner onboarding ran past April; we shipped nothing. *Early warning:* counsel won't commit to a lead time in week one.
2. **Freelancers convert instantly.** They want crypto *out*, not held — balances never sit, so there's no float and the spread is thin. *Early warning:* interviews describe same-day cash-out.
3. **Loss exposure.** Crypto-funded spend attracts fraud and first-party disputes the spread can't carry. *Early warning:* partners quote loss-sharing terms above our take rate.

## Open inputs
- `[ASSUMPTION: launch 6 April 2027]` — your brief said 6 April **2026**, which is past. Assumed next UK tax-year start.
- `[ASSUMPTION: test starts 5 January 2027]` — no test date given; this leaves ~9 weeks before build must start.
- Quillfinch's current permissions and the partner bank's crypto stance — unknown to me.
- Target take rate, expected balance size, loss tolerance — not supplied, and not guessed.
- The 8-week / 3-engineer figure is a **build** estimate with no scope attached. Two products from one such budget is unvalidated.

**Decision for the owner by 5 January 2027:** approve the four-week permission test and hold the three engineers unassigned until 29 January — or commit them now to the debit card and drop crypto from the April date.

---

Three things I'd push back on, briefly:

1. **The date.** Re-date it if you meant Q1 2027 rather than the tax-year start.
2. **Two products, one budget.** Eight weeks of three engineers is a build number. It doesn't cover FCA registration, partner onboarding, or card scheme certification, none of which engineering controls.
3. **Sequencing.** The card is the shippable one; the wallet is the one that might be blocked. Deciding the wallet's permission question in January is what lets you keep the April date either way.

Want me to write the companion memo for the debit card bet?
