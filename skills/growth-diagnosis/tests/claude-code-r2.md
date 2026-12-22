# Claude Code test, round 2: growth-diagnosis with the fintech-data server

*Round 2, after tightening the skill. Saved verbatim from Claude Code 2.1.270 (`claude -p`), 21 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with both skills in `.claude/skills/` and the fintech-data server registered. Word counts include only words with a letter or digit, from the title to the decision line. Fictional company; synthetic data. Educational, not legal, compliance or financial advice.*

**Prompt:** Activation dropped from around week 40. Is onboarding getting worse?

**Allowed tools:** Skill and the fintech-data server (11 tool results).

**Cost and time:** $0.2783, 41.1 s.

**Verdict: grounding check passes** (every number traces to a tool result). Finds P2 as a mix shift and sets aside weeks 50–51 (A1). **One slip the check can't see:** "roughly half the rate" is a ratio the model worked out itself, in words rather than digits.

---

## Headline

Onboarding is **not** getting worse. Activation fell from 0.4163 (weeks 31–39, n=5,126) to 0.3526 (weeks 40–48, n=8,502), and the decomposition by channel attributes almost all of it to **mix**: paid_social signups stepped from 134 in week 39 to 458 in week 40 and stayed there, and paid_social has always converted at roughly half the rate of every other channel.

## Evidence

| Figure | Baseline (w31–39) | Now (w40–48) |
|---|---|---|
| Activation rate (all) | 0.4163 (n=5,126) | 0.3526 (n=8,502) |
| Channel decomposition | — | mix −0.0623, rate −0.0055, interaction +0.0042 (change −0.0637) |
| paid_social share of signups | 0.2056 | 0.5054 |
| paid_social activation rate | 0.2514 | 0.2572 |
| Activation excl. paid_social, by week | 0.4724 (w39, n=453) | 0.4556 (w48, n=507) |
| kyc_submit_rate (all) | 0.784 | 0.7181 |
| kyc_submit_rate, paid_social only | — | 0.6074 (n=4,297) |
| deposit_rate, paid_social only | — | 0.6103 (n=2,222) |

## Hypotheses

1. **A paid_social scale-up at week 40 diluted the blend.** Evidence: the step in signups, the mix effect dominating, flat within-channel rates. *Check:* ask performance marketing for the week-40 budget/campaign change. **Confidence: high** — the step is on one week boundary and the mix effect accounts for nearly the whole change.
2. **Paid_social traffic is lower-intent, not badly onboarded.** Its drop sits at kyc_submit (0.6074) and first_deposit (0.6103); kyc_approval (0.8513) and first_transfer (0.8149) match other channels. *Check:* compare creative/landing-page intent and time-to-KYC. **Confidence: medium.**
3. **Mild genuine softening in partner and organic.** rate_effect −0.0086 and −0.0069. *Check:* per-partner trend. **Confidence: low** — small next to the mix effect.

## What the data can't tell us

Weeks 50 (0.2191) and 51 (0.0259) are **immature cohorts**, not a second collapse — exclude them. The data also can't say whether the paid_social spend is worth it; that needs cost and contribution per signup, which I haven't pulled.
