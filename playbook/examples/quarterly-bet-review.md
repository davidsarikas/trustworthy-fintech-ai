# Quarterly bet review: Q4 2025

*Fictional example. Quillfinch is an invented company, and its data is synthetic. Roles and verdicts are made up; every figure comes from the queries listed at the end, except those marked as targets.*

**Meeting:** 5 January 2026 · **Chair:** Chief executive · **Decisions needed:** 4

## Verdicts
| Bet | What we said would happen | What happened | Verdict | Owner |
|---|---|---|---|---|
| Paid social push | More customers at the same quality | 992 activated customers, up from 235, but the channel hasn't earned back its cost | **Hold** | Head of growth |
| Onboarding checklist | More people make a first deposit | 54.9% activated against 44.1% without it | **Scale** | Head of onboarding |
| New pricing page | More people activate | Looks like a win, but the test is broken | **Rerun** | Head of pricing |
| Partner P07 | High-value customers | Earned back 0.05 of its cost | **Stop** | Head of partnerships |

## The evidence behind each verdict
### Paid social push
- **Result:** signups from weeks 40 to 47 cost £106,652, up from £26,376 in the eight weeks before. They activate at 26.0%, about the same as before (25.0%).
- **Can we trust it?** The activation figure, yes: every signup has had four full weeks. Payback, not yet: across the year the channel has earned back 0.59 of its cost, and most of its customers are new.
- **Against our stop number:** none was set. That's the lesson.
- **Verdict:** hold spend where it is. Stop if the channel hasn't earned back `[target: 0.80]` of its cost by 30 March 2026.

### Onboarding checklist
- **Result:** 54.9% of people who saw it activated, against 44.1% who didn't.
- **Can we trust it?** Yes: the two groups were a similar size (1,337 and 1,410), as they should be.
- **Against our stop number:** none was set.
- **Verdict:** scale. The test ended in the second quarter, so we've waited too long.

### New pricing page
- **Result:** 55.8% activated against 42.7%, which looks like the best result of the year.
- **Can we trust it?** **No.** The test should have split people evenly, but logged 1,220 against 1,491. The new page's early drop-offs were never recorded, which flatters it.
- **Against our stop number:** none was set.
- **Verdict:** rerun, once the logging is fixed. Don't launch on this result.

### Partner P07
- **Result:** its 651 signups cost £61,845, and have earned back 0.05 of that. The other partners have all earned back more than they cost.
- **Can we trust it?** Yes: signups came in all year, and the gap to the next-lowest partner (1.09) is wide.
- **Against our stop number:** none was set.
- **Verdict:** stop, after legal has checked the notice period in the contract.

## Decisions we made but didn't carry out
**PLN pricing.** On 19 November 2025 we [decided to fix it](decision-record.md). The data says it hasn't been: in weeks 48 to 51 a PLN transfer still lost £5.91 on average, or £25,406 in total. The status report said "on track". The chief product officer owns this from today, and reports back to this group on 12 January 2026.

## What we learned about how we decide
- **We start bets without a stop number.** None of the four had one. From now on, no stop number means no budget. The [bet memo skill](../../skills/zero-to-one-bet-memo) works one out.
- **We check whether we decided, not whether it worked.** Every decision record now gets checked against the data on its check date.

## Bets starting next quarter
| Bet | Riskiest assumption | Stop number | Test date |
|---|---|---|---|
| [EUR invoicing for UK small businesses](../../skills/zero-to-one-bet-memo/examples/quillfinch-eur-invoicing.md) | The partner bank will approve it | A "no" from the bank, or fewer than 8 of 15 interviewees billing EU clients monthly | 16 February 2026 |

## What we're freeing up
The P07 budget goes to rolling out the onboarding checklist. We've proved that one works.

## Where the numbers come from
Run these on the [fintech-data server](../../mcp/fintech-data):

- `query_metric {"metric": "activations", "filters": {"channel": ["paid_social"]}, "weeks": [40, 47], "baseline_weeks": [32, 39]}`
- `query_metric {"metric": "activation_rate", "filters": {"channel": ["paid_social"]}, "weeks": [40, 47], "baseline_weeks": [32, 39]}`
- `query_metric {"metric": "acquisition_cost_gbp", "filters": {"channel": ["paid_social"]}, "weeks": [40, 47], "baseline_weeks": [32, 39]}`
- `query_metric {"metric": "contribution_to_acquisition_cost", "group_by": ["channel"]}`
- `query_metric {"metric": "contribution_to_acquisition_cost", "group_by": ["partner_id"]}`
- `query_metric {"metric": "acquisition_cost_gbp", "filters": {"partner_id": ["P07"]}}`
- `query_metric {"metric": "contribution_per_transaction_gbp", "filters": {"corridor": ["EUR-PLN", "GBP-PLN"]}, "weeks": [48, 51]}`
- `query_metric {"metric": "contribution_gbp", "filters": {"corridor": ["EUR-PLN", "GBP-PLN"]}, "weeks": [48, 51]}`

The server has no experiment data, so the two test results come from the [data card](../../datasets/quillfinch/DATA_CARD.md), patterns P6 and P7. Contribution here means transaction revenue minus transaction cost: it leaves out plan fees, card disputes and interest on balances.
