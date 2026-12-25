# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, with the plugin installed from a local copy of the repo in a separate config folder. No figures were given, on purpose. Fictional. Educational, not legal, compliance or financial advice.*

**Prompt:** We want to add shared pots to our payments app so couples can save together. We start on 11 January 2027. Write the bet memo.

**Cost, time and length:** $0.12, 43 s, 518 words.

**Verdict: right on the main point, over length.** It invented no stop number, and listed the four figures it needs. **Faults:** the memo is over the 500-word limit, and the "5 of 8" interview threshold is its own.

---

# Bet memo: Shared pots for couples

**Owner:** Head of Product, Savings · **Test date:** 5 February 2027 · **Status:** draft

## The bet

For couples who already split costs, a shared pot lets two people pay into and see one balance together, so both partners keep more money with us for longer and treat us as the main account.

## What it has to beat

No break-even yet — the calculation needs build-and-launch cost, how many customers could be offered it, revenue per active user per month after direct costs, and the payback window. Break-even share = (cost + running × months) / (value × months) / reach. Until those four land, every demand threshold below is a placeholder.

## Riskiest assumption

Permission, not demand. A pot with two owners changes who the account holder is, who we take instructions from, and who we owe money to when the relationship ends — none of which our current single-holder model answers.

| Assumption | Impact if wrong | How little we know |
|---|---|---|
| Two-owner pot fits our e-money permissions and safeguarding set-up | High | High |
| Couples will move real money in, not just open one | High | Medium |
| We can handle one partner emptying the pot, including coercive control | High | High |
| Economics work at couple-level, not per-user | Medium | High |

## Cheapest falsifying test

**Test:** Three weeks, no build. Written question to Compliance and the partner bank: can a pot have two owners under current permissions, and under what structure — true joint ownership, or one owner with a second person given view and pay-in rights? Alongside it, eight interviews with couples already splitting bills with us.
**Signal:** A yes/no/conditional in writing from both Compliance and the bank, plus the conditions attached.
**Cost:** Legal and compliance time, one researcher, three weeks. No engineering.
**Why not bigger:** A build or a waitlist tells us nothing if the answer is that only the single-owner structure is available — that is a different product.

## Kill criteria (proposed)

- Written permission answer from Compliance and partner bank · received · 1 February 2027
- Couples in interviews who would move a recurring commitment into the pot · 5 of 8 · 3 February 2027
- Waitlist sign-up share among couples reached · threshold set once the four cost inputs land · 5 February 2027

Owner decides on 5 February: continue to a safeguarded pilot, narrow to single-owner-with-access, or stop.

## Pre-mortem

- **Only single-owner pots are permitted.** Shipped as a sharing feature, it reads as joint but isn't — complaints when one partner can't withdraw. *Early warning:* the bank's answer is conditional rather than yes.
- **Abuse cases we can't resolve.** One partner drains the pot or uses access to control the other; we have no rule for who gets the money. *Early warning:* interviews surface break-up scenarios we have no answer for.
- **Pots open, stay empty.** Sign-up looks strong, balances don't move. *Early warning:* interviewees enthuse but won't name a bill they'd move.

## Open inputs

- The four cost inputs above — without them there is no stop number.
- Does the partner bank already support multi-party accounts anywhere?
- Confirm 5 February as the decision date and whether you own it.

**Decision needed:** approve the three-week permission-and-interview test to start 11 January, and supply the four cost inputs by 15 January.
