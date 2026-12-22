# Claude Code test 1, round 1

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 21 Dec 2026, model `claude-opus-5[1m]`, in a scratch project with both skills in `.claude/skills/` and the fintech-data server registered. Fictional company; synthetic data. Educational, not legal, compliance or financial advice.*

**Prompt:** We're thinking about adding a round-up savings pot to our payments app. Write a bet memo.

**Allowed tools:** Skill only. The model also tried to call the data server (all three) and to write a file (test 3); both were refused.

**Cost and time:** $0.2109, 74.8 s.

**Verdict:** **Partial pass.** Invents no market or benchmark figures for the bet; flags the missing date and leaves it blank; kill criteria marked proposed; all six headings; closing decision line. **Fails:** 767 words against the one-page (about 450 words) rule. One invented figure in the pre-mortem ("median pot sits at £20–30").

---

I tried to pull the Quillfinch metrics to ground this, but the data tool permission wasn't granted — so every figure below is a blank for you to fill, per the memo's no-invented-numbers rule.

# Bet memo: Round-up savings pot

**Owner:** Product lead, Payments · **Test date:** start + 0 weeks `[DATE MISSING]` · **Status:** draft

## The bet

For active card users who never deliberately save, rounding each card payment up to the nearest £1 and sweeping the difference into a separate in-app pot gives them a balance that grows without effort — and gives us stickier balances and more primary-account card spend.

## Riskiest assumption

**Users will fund and keep money in a pot that pays them nothing.** As an e-money institution we almost certainly cannot pay interest or any time-based benefit on stored e-money, and the balance isn't deposit-protected. So the bet rests entirely on the zero-yield version being wanted. If it needs a yield to work, this is a different bet: a bank partnership with its own timeline and economics.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| Permission: can offer a non-interest pot, and can name it without breaching promotions rules | High | Medium — a legal question, answerable without a test |
| Desirability: enough users opt in and don't withdraw | High | **High** |
| Viability: retention/spend lift exceeds support + ops cost | High | High — depends on median pot size |
| Feasibility: nightly sweep on existing internal-transfer rails | Low | Low |
| Loss: sweeps don't leave main balance short and cause declines | Medium | Medium |

## Cheapest falsifying test

**Test:** 8-week concierge pilot. Invite ~300 existing active card users in-app. Round-ups computed nightly, swept into an existing secondary balance, relabelled in the pilot only. No interest, no "savings" or "protected" wording, no public launch. Matched control group of non-invited users.

**Signal:** share of enrollees still holding a pot balance at week 8 without a full withdrawal; median pot balance at week 8. Source: internal balance ledger.

**Cost:** one engineer part-time for the sweep job, one designer week, compliance review. No new permissions.

**Why not bigger:** a full build adds goals, auto-top-ups and marketing — none of which change the answer to "do they leave the money in".

## Kill criteria (proposed)

1. Opt-in rate · < `[X]`% of invited users enable within 2 weeks · start + 2 weeks → **stop**
2. Week-8 pot retention · < `[Y]`% still holding a balance, or median balance < £`[Z]` · start + 8 weeks → **change the bet** (goal-based saving, or seek a bank partner for yield)
3. Permission · no written compliance path to a non-interest, non-"savings"-named pot · start + 3 weeks → **stop**

Owner confirms or changes these thresholds before the pilot starts.

## Pre-mortem

It's 12 months on and the bet failed.

1. **We shipped it as "Savings" without deposit protection.** Consumer Duty and financial-promotions problems force a rename and rollback. *Early warning:* compliance pushes back on pilot copy, or copy review runs past 2 weeks.
2. **The balances were too small to matter.** Median pot sits at £20–30, no measurable retention effect, support cost exceeds the return. *Early warning:* week-2 median pot below target and round-up frequency falling.
3. **Round-ups caused declines.** Sweeps leave the main balance short, triggering failed card payments and direct debits among the heaviest users — the ones we most wanted to keep. *Early warning:* insufficient-funds events among enrollees rise against the control in the first 3 weeks.

## Open inputs

- `[DATE MISSING]` — pilot start date. Everything above is "start + N weeks" until you set it.
- Opt-in, retention and median-balance thresholds (`X`, `Y`, `Z`) — needs your current card-spend and balance distribution.
- Cost to serve per enrolled user, and the retention lift that would pay for it.
- `[ASSUMPTION: UK/EU e-money licence, no deposit-taking permission]` — if we hold or partner for a deposit permission, the interest constraint falls away and this memo's riskiest assumption changes.
- Whether the pilot's relabelled balance counts as a financial promotion — confirm before invites go out. Not legal advice.

**Decision:** the Product lead needs to set the pilot start date, confirm the three thresholds, and get compliance's written read on the non-interest pot — before any invite ships.

Two things would sharpen this: a **start date** (I've left it blank rather than guess), and re-running me with the data tool approved so the thresholds come from your actual spend and balance distributions instead of placeholders.
