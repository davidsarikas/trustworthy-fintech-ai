# Claude Code test, round 1: growth-diagnosis with the fintech-data server

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 21 Dec 2026, model `claude-opus-5[1m]`, in a scratch project with both skills in `.claude/skills/` and the fintech-data server registered. Fictional company; synthetic data. Educational, not legal, compliance or financial advice.*

**Prompt:** Activation dropped from around week 40. Is onboarding getting worse?

**Allowed tools:** Skill and the fintech-data server. 13 server calls, including `decompose_change` by channel and by country.

**Cost and time:** $0.3105, 88.5 s, 17 turns.

**Verdict:** finds pattern P2 (a mix shift to paid_social, with each channel's own rate flat) and excludes the immature weeks 50–51 (A1). **Grounding check (`evals/grounding.py`) fails on one number:** "~3.5×" is a ratio the model worked out itself (458 ÷ 134), which the skill's rules forbid. Every other number traces to the 13 tool results.

---

## Headline

No. Onboarding held up — the drop is a **mix shift**. Paid social scaled ~3.5× in week 40 and now makes up half of signups, at an activation rate it has always had (~0.25). Every other channel's funnel is flat.

Overall activation rate: **0.4179 → 0.3535** (change −0.0644, −15.41%), weeks 32–39 (n=4,561) vs 40–47 (n=7,507).

## Evidence

| Figure | Baseline (w32–39) | Now (w40–47) |
|---|---|---|
| Channel decomposition | mix −0.0641 · rate −0.0070 · interaction +0.0067 | |
| paid_social share of signups | 0.2065 | 0.5074 |
| paid_social activation rate | 0.2495 | 0.2604 |
| paid_social weekly signups | 134 (w39) | 458 (w40) |
| Activation **excluding** paid_social | 0.4617 (n=3,619) | 0.4494 (n=3,698) |
| KYC submit rate, ex-paid_social | 0.8262 | 0.8321 |
| Deposit rate, ex-paid_social | 0.8091 | 0.7915 |

Where paid social loses people (w40–47, n=3,809): **KYC submit 0.6183** and **deposit 0.6104** — vs 0.8321 and 0.7915 elsewhere. Both pre-date the scale-up.

## Hypotheses

1. **Paid social budget/campaign expansion at week 40** — high confidence. Step change in one week, one channel, rate unchanged. *Check:* ask performance marketing what launched the week of 2025-10-13; confirm spend.
2. **Intent quality, not onboarding friction, is the binding constraint on paid social** — medium-high. Its two weak steps are *submit KYC* and *fund the account*, not approval. *Check:* split paid_social by creative/audience; look for sub-segments above 0.40.
3. **Residual within-channel softening** — low. rate_effect is only −0.0070, with partner (−0.0106) and organic (−0.0079) the largest. Not worth chasing yet.

## What the data can't tell us

- **Weeks 50–51 are immature cohorts** (0.2191, 0.0259) — excluded, not a real cliff.
- `contribution_to_acquisition_cost` fell in *every* channel, including referral (1.6048 → 0.6125). That's lifetime-to-date on younger cohorts, so it is **not** evidence of worse economics. Payback needs a cohort-age-matched comparison before anyone acts on it.
- Nothing here says the paid social cohort is bad business — only that it dilutes a blended rate. Judge it on its own cost per activation.
