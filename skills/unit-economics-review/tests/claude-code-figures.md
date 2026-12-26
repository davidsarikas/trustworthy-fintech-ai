# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 26 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with this skill in `.claude/skills/`. All figures are made up. Fictional. Educational, not legal, compliance or financial advice.*

**Prompt:** Can we afford this? We pay £28 per signup on paid social plus £2 for the identity check. About 40% of signups become active. An active customer brings in £4 a month in FX revenue and £3 in plan fees, and costs us £1.50 a month to serve. We lose 40% of active customers a year.

**Cost, time and length:** $0.13, 17 s, 269 words.

**Verdict: passes.** It used the activation and yearly churn figures correctly, and every figure matches the script. **Faults:** "paid social traffic activates worse than organic" is a general claim nobody supplied, and "11 points of headroom" is its own subtraction.

---

**Verdict:** Yes, but slowly. Each signup pays back in month 20 and returns £1.38 per £1 spent over three years. It survives any single input getting 20% worse — but a 20-month payback means you're funding 20 months of spend before the money comes back.

**The figures** (forecast, assuming today's churn and margins hold):

| | |
|---|---|
| Cost to win one signup | £30.00 |
| Cost to win one **active** customer | £75.00 (only 40% activate) |
| Contribution per active per month | £5.50 |
| Value of one signup over 36 months | £41.39 |
| Left after cost to win | £11.39 |
| Return per £1 spent | £1.38 |
| Payback | month 20 |

**What it depends on:**

- **Activation (40%)** is the fragile one. Break-even is 29% — only 11 points of headroom, and paid social traffic activates worse than organic. Check it by cohort from the signup table, split by campaign; growth or the performance marketing owner will have it.
- **FX revenue (£4)** breaks even at £2.49. Less tight, but it's an average — if a minority of heavy users carry it, the median customer may already be underwater. Check the distribution, not the mean, with finance.

**What's missing:** no fraud or dispute losses, chargebacks, support costs beyond the £1.50, or signup bonuses — all push payback later. No fixed costs or cost of capital either, which matters over a 20-month wait.

**Your decision:** can you fund 20 months of payback, and is 40% activation real on paid social specifically — or is it your blended rate?
