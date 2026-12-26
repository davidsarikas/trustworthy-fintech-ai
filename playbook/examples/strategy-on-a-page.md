# Strategy on a page: Quillfinch, 2026

*Fictional example. Quillfinch is an invented company, and its data is synthetic. The strategy and roles are made up; every figure comes from the queries listed at the end, except those marked as targets.*

**Owner:** Chief executive · **Date:** 12 January 2026 · **Next review:** 6 April 2026

## The problem we've chosen
Small businesses in the UK and EU that pay people abroad get poor rates and little help from their bank. They already earn us most of our money, but we spend like a consumer app.

## What the evidence says
- **Small businesses earn almost everything.** They brought in £1,115,740 of our £1,205,802 contribution in 2025, from 9,347 of 31,277 signups.
- **Consumers don't pay back.** They've earned 0.16 of what they cost to acquire; small businesses have earned 4.26 times theirs.
- **The argument against:** we turn away small businesses ourselves. In DE, only 37.1% now pass KYC, down from 82.1%. More demand won't help until that's fixed.

## Where we'll win
- **Customer:** small businesses that send money abroad every month.
- **Why us:** one account for getting paid, holding and sending money in several currencies.
- **How it makes money:** currency transfers earned £1,107,871 of last year's contribution; cards earned £97,931.

## What we'll do
| Priority | Why it comes first | Owner | We'll know it worked when |
|---|---|---|---|
| 1. Fix what's already broken | DE approvals and PLN pricing cost us customers and money we already have | Chief product officer | DE small business approval is back above `[target: 75%]`, and no route loses money, by 30 March 2026 |
| 2. Move acquisition spend to small businesses | They pay back and consumers don't | Head of growth | Small businesses are `[target: 45%]` of signups by 30 June 2026 |
| 3. Test EUR invoicing | It brings in the money that customers later send | Head of SMB product | The bank and customer tests pass by 16 February 2026 |

## What we won't do
- **Grow consumer signups with paid social,** even though it's the easiest way to a bigger number.
- **Launch in a new country,** because we can't yet approve customers reliably in one we're already in.
- **Launch lending or investing products,** because they'd need new permissions and skills while the basics need work.

## Limits we work inside
Any price change or new promotion goes through compliance first. EUR invoicing depends on the partner bank's approval. No extra headcount before the April review.

## What would change our mind
- If small business payback falls below `[target: 2 times]` cost by 6 April 2026, we'll reopen the choice of customer.
- If the partner bank says no to EUR invoicing, priority 3 stops and its team moves to priority 1.

## Where the numbers come from
Run these on the [fintech-data server](../../mcp/fintech-data):

- `query_metric {"metric": "contribution_gbp", "group_by": ["segment"]}`
- `query_metric {"metric": "contribution_gbp"}`
- `query_metric {"metric": "signups", "group_by": ["segment"]}`
- `query_metric {"metric": "signups"}`
- `query_metric {"metric": "contribution_to_acquisition_cost", "group_by": ["segment"]}`
- `query_metric {"metric": "kyc_approval_rate", "filters": {"segment": ["small_business"], "country": ["DE"]}, "weeks": [30, 47], "baseline_weeks": [0, 29]}`
- `query_metric {"metric": "contribution_gbp", "group_by": ["type"]}`

Contribution here means transaction revenue minus transaction cost: it leaves out plan fees, card disputes and interest on balances. Adding plan fees would raise both payback figures; by our estimate consumers would still be well below 1.
