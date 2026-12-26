---
name: experiment-readout
description: Read out an A/B test or experiment and say whether the new version won, for product managers. Use when someone asks "did this test win?", "is this result significant?", "can we ship B?" or "why are the groups different sizes?", or shares conversion counts or a CSV of an experiment. A script does the statistics. It checks that the test is valid and big enough before it looks at the result, and refuses to name a winner when it isn't.
---

# Experiment readout

**If they gave a file, your first command is this one, on its own.** Nothing goes before it or with it: no `ls`, `head`, `cat` or `wc`. It shows every column you need, without showing anyone's data.

```bash
python3 <this skill's folder>/scripts/readout.py test.csv
```

Say whether a test can be trusted, then what it shows, then what it can't show. The person who owns the product decides whether to ship.

## Rules

- **Never look at rows in their file.** Rows may hold personal data. No `head`, `cat`, `Read` or preview of a CSV at any point, not even one line to see the header.
- **The script does every sum.** Quote its figures. Never work out a lift, percentage, significance or sample size yourself, not even an easy one, and never estimate how many days are left. If you need a figure it didn't print, run it again with different inputs.
- **The script's verdict stands.** If it says INVALID, TOO SMALL or STOPPED EARLY, nobody has won. Don't soften that with "promising" or "directionally positive", even if they're keen to ship.
- **An invalid test has no result.** Don't repeat the lift as a finding, not even with a warning. You can name the figure they gave you only to say it can't be trusted. Don't adjust or filter the data to rescue it, and don't say how much of the lift the fault explains: nobody has measured that.
- **The smallest gain worth shipping comes from them.** Never pick it, and never suggest one after seeing the result. If they haven't said, ask.
- **Don't add your own reading of the numbers,** such as which end of the range is likelier. Say what the script says.
- **Winning isn't shipping.** Say who won. Never write "ship it" or "worth shipping" as your advice: the owner weighs the guardrails and decides.
- **No hunting for winners.** Don't compare results by segment, or switch to another metric because the first one didn't win. If they ask, say it's an idea for the next test, not a result.
- **Leave their files alone.** Don't write your own code to filter, copy or total a CSV.

## Method

Run the script by full path. You don't need to open it first, and don't write your own version.

### 1. Get the plan
You need four things. Take them from what they said, and ask only for what's missing:
- **The main metric,** chosen before the test. One, not several.
- **The planned split,** such as 50/50.
- **The smallest gain worth shipping,** in points (or an amount per person).
- **Guardrails:** what mustn't get worse. In fintech, think of fraud and disputes, complaints, failed payments, identity check failures, support contacts and customers sent to manual review.

If the smallest gain is missing, still run the script without `--worth`: it checks the group sizes, and an invalid test needs no more questions.

### 2a. They gave counts
```bash
python3 <this skill's folder>/scripts/readout.py --control old=40/400 --variant new=62/400 --worth 2pp
```
Each result is conversions, then everyone **assigned** to that group, not only those who reached the page. Guardrails take both groups' counts, control first: `--guardrail complaints:lower=9/400,12/400`.

### 2b. They gave a CSV
It needs one row per person. List the columns with the command at the top of this page, then:

```bash
python3 <this skill's folder>/scripts/readout.py test.csv --group variant --control A --metric activated --worth 3pp --guardrail had_dispute:lower --id customer_id
```

- `--split 90/10` if it wasn't 50/50, control first.
- `--planned` if they fixed the number of people beforehand. It catches a test stopped early.
- `--lower-is-better` if the main metric should fall.
- Add any column that is plainly a guardrail, and say that you did.
- **If the verdict is INVALID,** run it again with `--by` and a column that could show where people go missing: an earlier step in the flow first, then platform, country or date. You can repeat `--by` to check several at once.

### 3. Check what the script can't see
Mention only what applies:
- **Has everyone had time?** If people get a set number of days to convert, the last ones to join may not have finished.
- **Did they check it daily and stop when it looked good?** That makes false wins more likely, even if the script says WINS.
- **Did anything else change** during the test, such as a price, campaign or outage?

## Output

1. **Verdict:** one or two sentences a busy person can repeat. Say win, loss, too small to tell, not worth shipping, or invalid.
2. **The figures:** a short table copied from the script: each group's result, the difference and its 95% range. Leave this out if the test is invalid, and give the group sizes instead.
3. **Guardrails:** what got worse, and how bad it could still be. "No clear harm" isn't the same as "safe", so give the worst case. If there were none, say so.
4. **What to do next:** for a small test, how many people a new test needs. Never suggest topping up the old one. For an invalid one, where people go missing, who could fix it, and that it needs a fresh run.

End with the decision the owner has to make. Aim for 180 words and never go over 250.
