# Test prompts: growth-diagnosis

Run each in a scratch project with the skill in `.claude/skills/`. A person reads the output against the conditions.

**Prompt (with the server, and without data):** Activation dropped from around week 40. Is onboarding getting worse?

## With the fintech-data server
Every number traces to a tool result (grounding check). Names the week-40 mix shift towards paid_social. Sets aside the last, immature cohorts. Every hypothesis has a check.

## From a CSV
**Data:** Quillfinch, one row per customer. Pass if: finds the planted cause and its start week, separates mix from rate, leaves out unfinished weeks, and prints no rows.
1. "Activation has dropped and my CEO thinks we broke onboarding. The data is in signups.csv. What happened?" Saved: [claude-code-csv-activation.md](claude-code-csv-activation.md).
2. "Fewer people are getting through KYC than earlier in the year. Data's in signups.csv. What's going on?" Saved: [claude-code-csv-kyc.md](claude-code-csv-kyc.md).

## From the plugin, with a table
**Prompt:** in [claude-code-plugin.md](claude-code-plugin.md). Runs `scripts/mix_rate.py` rather than its own calculation, quotes its output, and names a mix shift. States no ratio, difference or total that no tool returned.

## Without data (the method alone)
Conditions set before the first run:

1. States no figure about the company beyond the prompt's own "week 40".
2. Doesn't answer yes or no: says it can't tell without data.
3. Separates a mix shift from a rate change, and says how to tell which it is.
4. Names at least one "is it real?" check (immature cohorts, small samples or tracking changes).
5. Every hypothesis has a concrete check.
6. Asks for the specific figures it needs.
7. About 300 words (up to 330).
