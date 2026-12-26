# Weekly business review: week 44

*Fictional example. Quillfinch is an invented company, and its data is synthetic. Roles and actions are made up; every figure comes from the queries listed at the end.*

**Meeting:** 17 November 2025 · **Chair:** Chief product officer · **Read before you come. We don't present slides.**

## The headline
Trading is steady: contribution is up 2.8% on last week. Activation fell 7.1pp for the first signups of the paid social push, because we bought a different mix of people, not because onboarding broke.

## Last week's actions
| Action | Owner | Due | Done? |
|---|---|---|---|
| Find out why DE small business KYC approval is low | Head of onboarding | 14 November 2025 | No: waiting for the provider's rejection reasons |

## What needs a decision
1. **Polish transfers lose money.** Shows: EUR-PLN loses £6.20 and GBP-PLN loses £5.44 per transfer on average, while every other route makes money. Likely cause: the price we charge, as both routes into PLN lose about the same. Next check: compare the live price with the approved price list. → [Decision record](decision-record.md)
2. **Paid social brought the wrong mix.** Shows: it went from 21.5% to 51.6% of signups, and only 24.0% of those activate. Its own rate barely moved. Likely cause: the bigger budget. Next check: does the extra volume pay back its cost? Decide at the quarterly review, or sooner if spend rises again.
3. **DE small business approvals are at 39.5%.** Shows: well under our 60% limit. Likely cause: unknown. Next check: read the rejection reasons for all 38 applicants.

## What we're not worried about, and why
- **Partner activation fell from 42.1% to 29.2%.** Partners are only 11.9% of this week's signups, so we'll look again when more have come through.
- **Activation for signups after week 40.** They haven't had 28 days yet, so any figure would look too low. We don't report it.

## New actions
| Action | Owner | Due |
|---|---|---|
| Bring a pricing decision on PLN routes | Head of FX | 19 November 2025 |
| Hold paid social spend at its current level | Head of growth | 17 November 2025 |
| Get KYC rejection reasons from the provider | Head of onboarding | 21 November 2025 |
| Review partner P04's card disputes, at 3.4% of payments | Head of partnerships | 24 November 2025 |

---

## The numbers

<!-- start: python playbook/weekly_review.py --week 44 -->

### Trading: week 44 (10 Nov 2025 to 16 Nov 2025) against week 43

| Measure | This week | Last week | Change |
| --- | --- | --- | --- |
| Signups | 913 | 937 | -2.6% |
| Transactions | 10,119 | 9,786 | +3.4% |
| Volume | £14,716,399 | £14,558,516 | +1.1% |
| Revenue | £66,832 | £66,013 | +1.2% |
| Contribution | £38,940 | £37,890 | +2.8% |
| Contribution per transaction | £3.85 | £3.87 | -0.5% |

### Onboarding: week 40 signups against weeks 36 to 39

Week 40 is the newest group that has had 28 days to activate.

| Step | Week 40 | Before | Change |
| --- | --- | --- | --- |
| Submitted KYC | 73.1% | 78.5% | -5.4pp |
| KYC approved | 84.9% | 85.0% | -0.1pp |
| First deposit | 71.5% | 76.1% | -4.7pp |
| First transfer | 78.4% | 82.5% | -4.1pp |
| **Activated** (transfer ÷ signup) | 34.7% | 41.9% | -7.1pp |

### Why activation moved, by channel

Total -7.1pp: who signed up -6.8pp, how each channel performed -0.4pp, both together +0.0pp.

| Channel | Share of signups before | Share now | Activation before | Now |
| --- | --- | --- | --- | --- |
| organic | 29.3% | 18.5% | 49.1% | 53.7% |
| paid search | 19.8% | 12.6% | 42.8% | 50.0% |
| paid social | 21.5% | 51.6% | 24.5% | 24.0% |
| partner | 18.9% | 11.9% | 42.1% | 29.2% |
| referral | 10.6% | 5.3% | 54.5% | 48.9% |

### Alerts

| Alert | Where | Value | Based on |
| --- | --- | --- | --- |
| KYC approval | DE small business | 39.5% | 38 applicants |
| Losing money | EUR-PLN | -£6.20 | 557 transfers |
| Losing money | GBP-PLN | -£5.44 | 360 transfers |
| Card disputes | P04 | 3.4% | 415 payments |

Limits: KYC approval under 60% with at least 30 applicants (week 40 signups); any currency route losing money per transfer (week 44); card disputes over 1% by partner with at least 100 payments (weeks 34 to 37, the latest with all disputes in).

<!-- end -->

## Where the numbers come from
The tables are the output of `python playbook/weekly_review.py --week 44`, which uses the [fintech-data server](../../mcp/fintech-data). The commentary quotes only those tables.
