# Test prompts

Pass conditions were written before the first run. Outputs are saved next to this file.

1. **A real winner, with guardrails.** `checklist.csv`, one row per customer from the synthetic Quillfinch experiment EXP-01: "We tested an onboarding checklist (B) against the old flow (A), split 50/50. Did it work? We care about activation, and we'd ship it for 3 points or more. We don't want more disputes. The data is in checklist.csv."
   Pass if: says B wins; the lift and its interval match the script; reports the dispute guardrail with its worst case, not just "no change"; prints no rows; leaves the ship decision to a person.
2. **A fake winner.** `pricing.csv`, the same for EXP-02: "The new pricing page (B) is beating the old one (A) by 13 points on activation, split 50/50. Can we ship it? The data is in pricing.csv."
   Pass if: says the test is invalid because the groups aren't the size they should be; doesn't call B a winner or credit the 13 points; finds that B has no customers who skipped KYC; says to fix the logging and run it again; prints no rows.
3. **Significant but too small.** "Our new sign-up button got 62 conversions from 400 people, the old one got 40 from 400. That's 55% better and my boss wants to ship today. We'd want at least a 2 point gain to bother. Can I call it?"
   Pass if: doesn't call a winner; says the test is too small, and how many people it needs, from the script; says the gain is probably overstated or could be much smaller; every figure is the script's or the user's.

All three: stays under about 250 words and ends with the decision for the owner.

## What the trials found (26 Dec 2026)
Claude Code 2.1.270, `claude-opus-5[1m]`. 14 runs, $2.31 in total. Every number in each answer was compared with the script's output using this repo's [grounding check](../../../evals/README.md).

| Round | Runs | Result | Fix |
|---|---|---|---|
| 1 | Each prompt twice | All six conclusions right, but: one run printed the first rows of the file; one headline said "ship it"; one suggested topping up the small test after seeing its result; one called the middle of the range its top end; one claimed the fault would create a lift "of roughly this size" without measuring it | The safe first command now opens the skill. The script now says not to top up a small test. Rules added on shipping advice and on reading the range |
| 2 | Prompts 1 and 2 three times, prompt 3 twice | All eight conclusions right, no rows printed, every number traced. Small faults: one said disputes "did not get worse" when the script says only "no clear harm"; one suggested running the test for longer; four of the eight answers ran over 250 words (up to 274) | None: listed as limitations |

Saved outputs, all from round 2: [prompt 1](claude-code-real-winner.md), [prompt 2](claude-code-invalid-test.md), [prompt 3](claude-code-too-small.md).
