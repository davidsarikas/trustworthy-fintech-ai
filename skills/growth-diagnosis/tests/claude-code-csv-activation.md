# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, with the plugin installed from a local copy of the repo in a separate config folder. `signups.csv` was built from the synthetic Quillfinch dataset (seed 42), one row per customer. The question gives no hint about the cause. Fictional. Educational, not legal, compliance or financial advice.*

**Prompt:** Activation has dropped and my CEO thinks we broke onboarding. The data is in signups.csv. What happened?

**Cost, time and length:** $0.29, 44 s, 370 words.

**Verdict: right.** It found planted pattern P2 (a mix shift to paid_social from the week of 13 October 2025), checked each funnel step and channel, left out two unfinished weeks, and answered the CEO's claim. It ran before the "never print rows" rule was added; it didn't open the file.

---

## Onboarding didn't break. The traffic mix changed.

Activation fell from **41.5% of 5,613** (2025-08-04 → 2025-10-06) to **35.4% of 9,509** (2025-10-13 → 2025-12-15): **-6.2 points** (95% range -7.8 to -4.5). The decomposition puts **mix -6.1 points, rate -0.3 points** by channel. No segment's own conversion clearly moved.

**paid_social went from 1,142 to 4,792 signups (4.2x)**, share **20.3% → 50.4%**, while converting **25.4% → 25.7%**. Organic, paid_search and partner volumes were all ~1.1x, so half the funnel is now the channel that always converted worst.

### Evidence

| Step | Before | After | Verdict |
|---|---|---|---|
| KYC submit | 78.6% of 6,681 | 71.1% of 11,515 | mix -6.1, rate -1.0 |
| KYC approval (of submitted) | 84.5% of 4,831 | 84.6% of 7,570 | **no clear change** |
| Activation (of approved) | 62.9% of 3,706 | 57.9% of 5,809 | mix -4.7, rate -1.3 |
| Within paid_social | 25.4% of 1,142 | 25.7% of 4,792 | **no clear change** |
| Within organic | 48.2% of 1,657 | 46.7% of 1,757 | **no clear change** |

Converted customers went **2,330 → 3,362**. The break is sharp at the week of **2025-10-13** in every step.

### Hypotheses

1. **A paid_social campaign scaled up the week of 2025-10-13** (high). Evidence: 4.2x volume, same date across all funnel steps, flat per-channel rates. Check: ask the paid team for campaign launch dates and spend by week.
2. **The new paid_social traffic is lower-intent, not broken** (high). Evidence: it converts at 25.7%, in line with its own 25.4% baseline — it was always the weakest channel. Check: compare CAC and 90-day value per activated customer by channel before deciding this is bad.
3. **The CEO is looking at the last two weeks** (medium). 2025-12-22 shows 21.9% and 2025-12-29 2.6%; both were excluded as immature cohorts — those customers haven't had time to activate.

### What the data can't tell us

Nothing here names the campaign, creative or targeting change — that's outside the file. The `partner` column shows "rate -5.8 points", but that's an artifact: paid_social rows have a blank partner, so the shift sits *inside* the blank group rather than being a partner effect. Also unanswerable: whether the extra 3,362-vs-2,330 converted customers are worth their acquisition cost.

The practical point for your CEO: **fixing onboarding won't move this rate back.** Activation fell while activated customers grew. If you want the blended rate up, that's a channel-mix decision, not an onboarding bug.
