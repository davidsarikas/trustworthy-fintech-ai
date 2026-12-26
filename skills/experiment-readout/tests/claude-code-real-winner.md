# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 26 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with this skill in `.claude/skills/`. The company and data are made up. Educational, not legal, compliance or financial advice.*

**Prompt:** We tested an onboarding checklist (B) against the old flow (A), split 50/50. Did it work? We care about activation, and we'd ship it for 3 points or more. We don't want more disputes. The data is in checklist.csv.

**Cost, time and length:** $0.15, 18 s, 225 words.

**Verdict: passes.** B is the planted winner, every figure matches the script, and the dispute guardrail comes with its worst case. **Faults in the other two runs of this prompt:** one said "Disputes did not get worse" in its opening line, which is firmer than the script's "no clear harm", and one suggested running the test for longer. This run has neither.

---

**Verdict: B wins on activation, and the whole confidence range clears your +3 point bar.** Group sizes passed the split check (A 1,410 / B 1,337 against a planned 50/50).

| | A (old flow) | B (checklist) | Difference |
|---|---|---|---|
| Activation | 44.1% | 54.9% | **+10.8pp** (+24% relative) |
| 95% range | | | +7.1pp to +14.5pp |

The test was underpowered on paper — 35% chance of catching a true 3pp gain, and 8,654 people would be needed for 80%. That doesn't bite here, because the entire interval sits above 3pp.

**Guardrails.** Disputes: 2.3% → 2.0%, a change of -0.3pp. No clear harm, but the range still allows up to +0.9pp worse, so you can't call it proven safe on disputes.

**What the numbers can't see:**
- If activation has a time window, people assigned in the last days of the 42-day run may not have finished converting.
- If someone watched this daily and stopped when it looked good, false wins get more likely regardless of the verdict.
- Anything else that changed during those 42 days — campaign, pricing, outage — isn't separated out here.

Your call: B won on the metric you picked, and disputes show no clear harm but a worst case of +0.9pp. Whether that dispute ceiling is acceptable is the decision you own.
