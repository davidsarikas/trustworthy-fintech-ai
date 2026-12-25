# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, with the plugin installed from a local copy of the repo in a separate config folder. `signups.csv` was built from the synthetic Quillfinch dataset (seed 42), one row per customer. The question gives no hint about the cause. Fictional. Educational, not legal, compliance or financial advice.*

**Prompt:** Fewer people are getting through KYC than earlier in the year. Data's in signups.csv. What's going on?

**Cost, time and length:** $0.28, 60 s, 331 words.

**Verdict: right.** It found planted pattern P1 (German small-business approvals collapse from the week of 4 August 2025) and used German consumers as a comparison, and separately found P2. An earlier run also got both, but printed three rows of the file; the skill now forbids that, and this run didn't.

---

Two separate things are happening, and they started at different times.

## Headline
The approval step genuinely got worse for **German small businesses** — a step change the week of **2025-08-04**, from 79.0% to 36.8% of submitted applications. On top of that, a **paid_social surge from 2025-10-13** pulled the overall rate down through mix alone. Fixing onboarding broadly won't help; the DE business flow is the thing that broke.

## Evidence

| Measure | Before | After | Note |
|---|---|---|---|
| KYC approved, all signups | 66.5% of 6,142 | 60.9% of 10,513 | −5.6 pts, break at 2025-10-13 |
| └ by channel | mix **−5.1 pts**, rate +0.0 pts | | mix shift, not worse conversion |
| └ paid_social share | 20.2% (n=1,239) | 50.2% (n=5,282) | converts 52.9% → 51.7% |
| Approved \| submitted | 88.2% of 8,080 | 84.5% of 11,968 | −3.8 pts, break at 2025-08-04 |
| └ DE + small_business | 79.0% of 509 | 36.8% of 750 | **−42.2 pts** |
| └ DE + consumer | 88.0% of 1,151 | 91.0% of 1,748 | +3.0 pts (control) |
| └ FR + small_business | 90.2% of 367 | 81.1% of 567 | −9.1 pts |

Weekly DE small_business: 73.5% (07-28) → 38.5% (08-04) → 9.1% (08-11). A one-week cliff, not a drift.

## Hypotheses

1. **A verification rule or vendor changed for DE company KYB around 2025-08-04.** *Evidence:* step change confined to one country × segment; DE consumers improved over the same window. *Check:* release/policy log for KYB in the week of 2025-08-04; pull DE business rejection reason codes before vs after. *Confidence: high* — the control rules out a DE-wide or company-wide cause.
2. **Paid_social is bringing lower-intent signups.** *Evidence:* 4.3x volume, share 20.2% → 50.2%; its own rate barely moved (52.9% → 51.7%), but it converts below organic (72.3%). *Check:* ask acquisition what launched on 2025-10-13. *Confidence: high* for the mix mechanics.
3. **A milder version of #1 reached FR.** −9.1 pts there. *Confidence: low* — could be unrelated.

## What the data can't tell us
Why DE business approvals fell — no rejection reasons in the file. The week of **2025-12-29 is excluded as unfinished** (35.9%); don't read that as a further drop. And the two effects are independent: the DE break predates the paid_social surge by about two months.
