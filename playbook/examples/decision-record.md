# Decision: put the price of PLN transfers back above cost now

*Fictional example. Quillfinch is an invented company, and its data is synthetic. Roles, options and actions are made up; every figure comes from the queries listed at the end, except those marked as targets.*

**Date:** 19 November 2025 · **Decider:** Chief product officer · **Consulted:** Head of FX, finance, compliance, customer support · **Status:** decided
**Can we undo it?** Easily: it's a price setting · **Check it on:** 5 January 2026

## What we're deciding, and by when
Whether to correct the price of transfers into Polish złoty this week. If we do nothing, the average transfer keeps losing money, and the more customers send, the more we lose.

## What we know
- Since week 20, a PLN transfer has lost £5.95 on average. Before that it made £8.09.
- From week 20 to week 44 that added up to a £100,847 loss on 16,955 transfers. The last four weeks alone lost £20,928.
- Total contribution over the same weeks was £697,711, which is why nobody noticed.
- It changed in a single week, from +£8.89 in week 19 to -£6.89 in week 20. That points to a setting, not a market move.

## What we don't know
- **Who changed the price, and whether anyone approved it.** It doesn't change this decision, but it does change how we stop it happening again.
- **How many customers will leave at the higher price.** Losing PLN transfers wouldn't hurt profit, as the average one loses money today. Losing those customers' other business would.

## Options
| Option | For | Against |
|---|---|---|
| A. Go back to the earlier price | Stops the loss; customers have paid it before | Some customers will see a price rise |
| B. Pause PLN transfers | Stops the loss at once | Lets down customers who rely on it, over our own mistake |
| C. Do nothing and watch | No customer notices | Keeps losing money, and more as volume grows |

## Decision and why
**Option A.** The earlier price made money, and customers used it.

**Strongest argument against:** customers have had the low price for months. To them this is a rise, not a correction, and small businesses that send wages to Poland will feel it most.

## Who needs to be asked first
- **Compliance:** what notice do customers need before the price goes up, and what can we say about why? Nothing changes until we have that answer in writing.
- **Finance:** confirm the loss, and that no other route is priced below cost.
- **Customer support:** a short, honest explanation before the change goes live.

## Actions
| Action | Owner | Done by |
|---|---|---|
| Get compliance's answer on customer notice | Head of FX | 21 November 2025 |
| Restore the price, after any notice period | Head of FX | 1 December 2025 |
| Add an alert for any route that loses money | Head of data | 24 November 2025 |
| Require two people to approve a price change | Chief product officer | 1 December 2025 |

## Check on 5 January 2026
- **It worked if:** a PLN transfer makes at least `[target: £5]` on average in the latest four weeks.
- **Undo it if:** PLN transfers fall by more than `[target: 40%]`.
- **What happened:** the loss didn't stop. See the [quarterly bet review](quarterly-bet-review.md#decisions-we-made-but-didnt-carry-out).

## Where the numbers come from
Run these on the [fintech-data server](../../mcp/fintech-data):

- `query_metric {"metric": "contribution_per_transaction_gbp", "filters": {"corridor": ["EUR-PLN", "GBP-PLN"]}, "weeks": [20, 44], "baseline_weeks": [0, 19]}`
- `query_metric {"metric": "contribution_gbp", "filters": {"corridor": ["EUR-PLN", "GBP-PLN"]}, "weeks": [20, 44]}`
- `query_metric {"metric": "contribution_gbp", "filters": {"corridor": ["EUR-PLN", "GBP-PLN"]}, "weeks": [41, 44]}`
- `query_metric {"metric": "contribution_gbp", "weeks": [20, 44]}`
- `query_metric {"metric": "contribution_per_transaction_gbp", "filters": {"corridor": ["EUR-PLN", "GBP-PLN"]}, "group_by": ["week"], "weeks": [19, 20]}`
