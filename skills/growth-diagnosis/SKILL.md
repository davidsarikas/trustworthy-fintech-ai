---
name: growth-diagnosis
description: Diagnose why a conversion, activation or approval rate moved, straight from a CSV export. Use when someone asks "why did X go up or down?", "what's driving this drop?" or "is this change real?", or shares signup or funnel data. A script finds when the rate moved, leaves out customers too recent to judge, separates a change in customer mix from a real change in conversion, and names the segments behind it. Ends with ranked hypotheses that each have a check.
---

# Growth diagnosis

Explain why a metric moved, with every claim traceable to data, and hand back a short list of hypotheses a person can check. Don't recommend a decision; the person who owns the metric decides what to do.

## Rules

- **Numbers come from data, never from you.** Quote figures as a tool, query or table gave them, rounded if you like. If you didn't get a number from a tool, don't state it. Never do arithmetic in your head: no differences, ratios, shares or "x times". That includes approximate ones: write "from 134 to 458", not "~3.5×", "tripled", "+324" or "up by 324", unless a tool returned that ratio or difference. If you need a derived figure, get it from a tool (a baseline comparison, a decomposition) or say it needs computing.
- **Rates and counts are different claims.** A rate needs its denominator: say how many it's out of (`n`).
- **Description is not cause.** The data shows where and when a metric moved. Why it moved usually needs evidence from outside the data (a release, a policy, a partner change). Label each cause as a hypothesis.
- **Never print rows from their file.** No `head`, `cat`, `Read` or similar on a CSV, not even to see the header: rows may hold personal data. The script's first command lists the columns.
- **Say when you don't know.** "The data can't separate these two explanations" is a valid finding.

## Start from what they have

- **A CSV file:** run the script below. Don't ask them to summarise it first.
- **Data tools** (such as the `fintech-data` server): use those, following the method.
- **Two periods in a table:** use `scripts/mix_rate.py` (step 3).
- **Only a question:** ask for a CSV export with one row per customer: signup date, whether they converted (or the date they did), and columns such as channel, country and customer type. Say they should leave out names, emails and account numbers. Give a short plan while you wait.

### Diagnosing a CSV
Run the scripts by full path, as shown; you don't need to open them first, and don't write your own version. They print totals, never individual rows.

```bash
python3 <this skill's folder>/scripts/diagnose_csv.py data.csv
python3 <this skill's folder>/scripts/diagnose_csv.py data.csv --when signup_date --hit activated
```

- `--hit` is the outcome: 1/0, yes/no, or a date that's blank if it never happened. For a table of counts, `--hit` is the number converted and `--n` the number they came from.
- `--where country=DE` looks inside one group. Use it for one step of a funnel, e.g. `--hit approved --where submitted=1`, and to check a segment the first run points to. Repeat it to combine: `--where country=DE --where segment=small_business`.
- `--split 2025-10-13` compares before and after a date they give you. Without it, the script finds the clearest break. `--by month` and `--dims a,b` are there if needed.

Then:
1. **Read the verdict first.** If it says no clear change, tell them that and stop: there's nothing to explain.
2. **If it's a rate change and the file has funnel steps,** run it again for each step to find which one moved.
3. **If recent periods were left out as unfinished,** say so, because people often mistake those for the drop.
4. Go to step 5 of the method. Steps 1 to 4 are done.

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

A mix shift and a rate change call for different responses, so always say which one you found. Use a decomposition tool if one is available; otherwise run this skill's own script. Don't estimate the effects by eye, and don't write your own version of the calculation.

If you only have a summary table for two periods, pass it as JSON, `[n, rate]` per segment. The numbers here are only an example:

```bash
echo '{"baseline": {"segment_a": [500, 0.31], "segment_b": [900, 0.62]}, "current": {"segment_a": [1200, 0.30], "segment_b": [950, 0.61]}}' | python3 <this skill's folder>/scripts/mix_rate.py
```

Look for **concentration**: a fall that sits almost entirely in one segment (one country × one customer type, say) points to a specific cause in that segment, even if the overall change looks modest.

### 4. Locate it in time
Query the moving segment week by week. Is it a step change (something switched on a specific date), a gradual trend, or a one-off spike? The start date is the best clue to the cause, so report it.

### 5. Rank hypotheses, each with a check
Give two to four hypotheses, most likely first. For each:

- **Evidence:** the numbers from steps 1–4 that support it.
- **Check:** one concrete thing a person can do to confirm or rule it out, such as a query, a log to read, or a team to ask.
- **Confidence:** high, medium or low, with a reason.

## Output

1. **Headline**: one or two sentences a busy person can repeat: what moved, where, from when, and whether it's a mix shift or a rate change. Add what that means for them, e.g. "onboarding didn't get worse, so fixing it won't bring the rate back".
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

Without these tools, start from what they have, as above.
