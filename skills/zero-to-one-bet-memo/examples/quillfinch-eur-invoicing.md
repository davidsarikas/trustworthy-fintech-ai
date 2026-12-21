# Worked example: EUR invoicing for UK small businesses

*Fictional. Quillfinch is an invented company and every figure below is supplied in the prompt for this example. Educational, not legal, compliance or financial advice.*

## Prompt

> We're Quillfinch, a UK/EU payments and FX app. We want to let our UK small-business customers send invoices to EU clients and get paid in EUR into Quillfinch, then convert to GBP when they choose. We have about 4,000 active UK small-business customers. Our partner bank's EUR collection accounts are live for consumers but not yet approved for business use. Two engineers for six weeks is our budget. We start on 5 January 2026. Write the bet memo.

## Memo

# Bet memo: EUR invoicing for UK small businesses
**Owner:** Head of SMB product · **Test date:** 16 February 2026 · **Status:** draft

## The bet
UK small-business customers who bill EU clients get paid in EUR inside Quillfinch and convert when they choose, so we earn FX revenue on money that today arrives at their high-street bank.

## Riskiest assumption
**Our partner bank will approve EUR collection accounts for business customers on terms we can live with.** Without that, nothing else can be built.

| Assumption | Heading | Impact if wrong | How little we know |
|---|---|---|---|
| Partner bank approves business EUR accounts | Permission | High | High |
| Enough customers bill EU clients regularly | Desirability | High | Medium |
| FX margin covers collection and support costs | Viability | High | High |
| Invoice-fraud losses stay small | Loss | Medium | High |
| We can build invoicing in six weeks | Feasibility | Medium | Low |

## Cheapest falsifying test
- **Test:** before any build, take a written proposal to the partner bank: business EUR collection for existing UK small-business customers, with our KYB and monitoring controls. In parallel, interview 15 customers who already receive EUR payments.
- **Signal:** the bank's written answer and conditions; for demand, how many of the 15 bill EU clients at least monthly.
- **Cost:** product lead and compliance lead time over six weeks; no engineering.
- **Why not a bigger test:** a build or a waitlist only tests demand, and demand is worth nothing until permission is settled. A waitlist would also need compliance sign-off, as it would advertise an account.

## Kill criteria (proposed)
- Partner bank answer · written yes, or conditions we can meet · by 16 February 2026. A no stops the bet.
- Interviews · at least 8 of 15 bill EU clients monthly · by 16 February 2026. Fewer: change the bet to a smaller segment, or stop.
- Owner: Head of SMB product. On two passes, engineering starts.

## Pre-mortem
1. **The bank approved, then added conditions that made it uneconomic.** Early warning: questions about monitoring costs or per-account fees in the first meeting.
2. **Customers wanted EUR in, but converted straight away at the cheapest rate,** so FX revenue was small. Early warning: interviewees comparing us on rate alone.
3. **Fake-invoice fraud rose** once customers could receive money from new payers. Early warning: unknown payers in the first collections.

## Open inputs
- `[ASSUMPTION: FX margin per EUR collected]`: needed before the viability row can be rated.
- Expected collection volume per customer: not given.
- Compliance view on whether interviews may mention the feature by name.

**Decision for the owner:** confirm or change the kill criteria before 5 January 2026.
