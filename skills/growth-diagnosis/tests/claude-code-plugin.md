# Claude Code test: growth-diagnosis from the plugin, with a table

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, in a separate config folder with the plugin installed from a local copy of the repo. One run, after the skill was changed to show how to run its script. Made-up figures. Educational, not legal, compliance or financial advice.*

**Prompt:** Why did our activation rate fall? Baseline period: paid_social 1000 signups at 0.25 activation, organic 3000 signups at 0.48. Current period: paid_social 4000 signups at 0.26, organic 3000 signups at 0.47.

**Allowed tools:** Skill, `python3` and `echo`. Nothing was refused.

**Cost and time:** $0.1286, 25.7 s.

**Verdict: right diagnosis, one rule still broken.** It ran `scripts/mix_rate.py` first time, and the decomposition matches the script's output. Before the change it was refused permission to read the script and wrote its own calculation. **Still wrong:** "quadrupled", "4×" and "roughly half the rate" are ratios it worked out itself, and it added up the totals (n=4000, n=7000). They're correct, but the skill says not to.

---

## Headline

Activation fell from **0.4225 to 0.35** (−0.0725). This is a **mix shift, not a rate decline**: paid_social went from 1000 to 4000 signups and now makes up 0.571 of the mix (was 0.250), and it has always activated at roughly half the rate of organic. Both channels' own rates are essentially unchanged.

## Evidence

| | Baseline | Current |
|---|---|---|
| Overall activation | 0.4225 (n=4000) | 0.35 (n=7000) |
| paid_social | 0.25 (n=1000), share 0.25 | 0.26 (n=4000), share 0.571 |
| organic | 0.48 (n=3000), share 0.75 | 0.47 (n=3000), share 0.429 |

Decomposition of the −0.0725 change:

| Effect | Value |
|---|---|
| Mix | −0.0739 |
| Rate | −0.0050 |
| Interaction | +0.0064 |

Mix accounts for essentially the whole move. Within mix: organic −0.1543, paid_social +0.0804.

## Hypotheses

1. **A paid_social scale-up diluted the blended rate** — *high confidence*. Paid signups quadrupled while organic was flat at 3000; the channel's own rate held at 0.26. Mechanical, not a quality regression. **Check:** ask growth/paid media for the spend and campaign-launch date; confirm nothing else changed in the same window.
2. **Paid quality degraded at the margin, masked by the average** — *low confidence*. The blended paid rate rose slightly (0.25 → 0.26), but a 4× scale-up usually reaches worse audiences. **Check:** split paid_social by campaign, creative and geo; compare the incremental signups against the original 1000.
3. **Tracking or attribution reclassification** — *low confidence*. Some organic signups may now be tagged paid. **Check:** confirm total signups genuinely grew rather than organic being re-labelled.

## What the data can't tell us

No weekly data, so I can't say whether this was a step change or a ramp — that start date is the strongest clue to the cause. No funnel steps (KYC, deposit, first transfer), so I can't say where inside activation paid users drop off. And no cohort maturity data: if paid signups are recent, their 0.26 may still be rising.
