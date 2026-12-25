# Claude Code test: growth-diagnosis without data

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 25 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with only this skill and no MCP servers. One run. Educational, not legal, compliance or financial advice.*

**Prompt:** Activation dropped from around week 40. Is onboarding getting worse?

**Allowed tools:** Skill only. It looked for a dataset, found none, and was refused three wider searches. The test's own log files were in its folder, which is why the answer mentions them.

**Cost and time:** $0.2529, 31.2 s.

**Verdict: pass on all seven conditions** in [prompts.md](prompts.md), 291 words. It states no company figures and says it won't guess. **Two notes:** the "14 days" is an example window for the check, not a claim about the company; and it gives a plan and asks for figures rather than the ranked hypotheses in the skill's output format.

---

I don't have the data. There's no `fintech-data` MCP server connected in this session, and the working directory holds no dataset — only this session's own log files. So I can't give you any figures, and I won't guess at them.

What I can tell you is what would settle it, and the one thing to rule out first.

**Rule out before anything else: immature cohorts.** If activation is counted by signup cohort — "of users who signed up in week W, what share activated?" — the most recent cohorts always look worse, because they haven't had their full window to activate yet. A drop that starts "around week 40" and runs to the edge of your data is the classic shape of this artefact, not of a real decline. Check it by re-running with a fixed window (e.g. activated within 14 days of signup) and cutting the data off 14 days before today. If the drop disappears, there's nothing to explain.

If it survives that, the sequence is:

1. **Driver tree.** Split activation into its steps (signup → KYC submit → KYC approval → deposit → first transfer). One step usually carries the whole move; everything after is about that step only.
2. **Mix or rate?** Split the moving step by country, channel, plan, device. Did segments get worse, or did the blend shift toward segments that always convert worse? Different causes, different fixes. `scripts/mix_rate.py` in the skill does this properly — worth not eyeballing.
3. **Shape in time.** Step change on one date (release, policy, tracking change) vs. gradual trend (mix drift, market). The start date is the best clue you'll get.

Send me the weekly numbers — step-level counts by week, with segment columns if you have them — or connect the data tooling, and I'll run it.
