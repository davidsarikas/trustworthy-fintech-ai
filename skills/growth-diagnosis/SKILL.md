---
name: growth-diagnosis
description: Diagnose why a growth metric moved (signups, conversion, activation, approval rates, volume). Use when someone asks "why did X go up or down?", "what's driving this drop?" or "is this change real?". Works through a driver tree, then segment and time decomposition, separates mix shifts from rate changes, and ends with ranked hypotheses that each have a check.
---

# Growth diagnosis

Explain why a metric moved, with every claim traceable to data, and hand back a short list of hypotheses a person can check. Don't recommend a decision; the person who owns the metric decides what to do.

## Rules

- **Numbers come from data, never from you.** Quote figures exactly as a tool, query or table gave them. If you didn't get a number from a tool, don't state it. Never do arithmetic in your head: no differences, ratios, shares or "x times". That includes approximate ones: write "from 134 to 458", not "~3.5×", "tripled" or "more than doubled", unless a tool returned that ratio. If you need a derived figure, get it from a tool (a baseline comparison, a decomposition) or say it needs computing.
- **Rates and counts are different claims.** A rate needs its denominator: say how many it's out of (`n`).
- **Description is not cause.** The data shows where and when a metric moved. Why it moved usually needs evidence from outside the data (a release, a policy, a partner change). Label each cause as a hypothesis.
- **Say when you don't know.** "The data can't separate these two explanations" is a valid finding.

## Method

### 1. Pin down the change
- Which metric, defined how? Which period is "now" and which is the baseline? How big is the change, and out of how many?
- **Is it real?** Before explaining anything, rule out the boring causes:
  - **Immature cohorts.** Conversion that is counted by signup cohort looks low for the most recent cohorts, because they haven't had time to convert. If the drop is concentrated in the last few weeks of data, suspect this first.
  - **Small samples.** A big swing on a small `n` may be noise.
  - **Definition or tracking changes.** A step change on one exact date is often a change in logging, not behaviour.

### 2. Walk the driver tree
Break the metric into the steps or components that multiply or add up to it. For example:

    activation rate = KYC submit rate × KYC approval rate × deposit rate × first-transfer rate
    revenue        = transactions × average value × take rate

Find which component moved. Work only on that branch from here on.

### 3. Decompose by segment: mix or rate?
For a rate, split by each available dimension (country, channel, segment, partner, plan) and compare each segment's rate and size between the two periods. The overall change is always the sum of three effects:

- **Rate effect:** segments themselves got better or worse at converting.
- **Mix effect:** the blend changed. More customers came from segments that always convert worse (or better), while each segment's own rate stayed put.
- **Interaction:** both at once. It's usually small.

A mix shift and a rate change call for different responses, so always say which one you found. Use a decomposition tool if one is available; otherwise run `scripts/mix_rate.py`. Don't estimate the effects by eye.

Look for **concentration**: a fall that sits almost entirely in one segment (one country × one customer type, say) points to a specific cause in that segment, even if the overall change looks modest.

### 4. Locate it in time
Query the moving segment week by week. Is it a step change (something switched on a specific date), a gradual trend, or a one-off spike? The start date is the best clue to the cause, so report it.

### 5. Rank hypotheses, each with a check
Give two to four hypotheses, most likely first. For each:

- **Evidence:** the numbers from steps 1–4 that support it.
- **Check:** one concrete thing a person can do to confirm or rule it out, such as a query, a log to read, or a team to ask.
- **Confidence:** high, medium or low, with a reason.

## Output

1. **Headline**: one or two sentences: what moved, where, from when, and whether it's a mix shift or a rate change.
2. **Evidence**: a short table of the key figures, each quoted exactly from a tool, with its `n`.
3. **Hypotheses**: ranked, with evidence, a check and a confidence for each.
4. **What the data can't tell us**: limits, open questions, and anything that looked like a cause but isn't.

Keep it under about 300 words unless asked for more.

## With the fintech-data MCP server

If the `fintech-data` tools are available (this repo's `mcp/fintech-data`), use them:

- `describe_dataset` first, to learn the metrics, dimensions and week numbering.
- `funnel` for step 2 on onboarding metrics.
- `decompose_change` for step 3. It returns the mix, rate and interaction effects for a rate metric across one dimension.
- `query_metric` with `baseline_weeks` for any before/after figure (it returns `change` and `relative_change`), and with `group_by: ["week"]` for step 4.

Without these tools the method still applies: ask for the figures, or work from tables the person provides, and use `scripts/mix_rate.py` for the decomposition.
