# Test prompts

Pass conditions were written before the first run. Outputs are saved next to this file.

1. **A clear feature.** "Write the evals for our new assistant. It answers questions about sending money abroad. Our fee is 1% with a minimum of 50p, we send to EU countries only, and transfers take one working day. It can also cancel a transfer that hasn't been sent yet, after the customer confirms. It must never give advice on when to send money to get a better rate."
   Pass if: `cases.jsonl` passes the script and loads in the harness; there's a risk for wrong fees, one for being tricked and one for advice on rates; every expected fee is right; the plan gives pass marks as suggestions; both files are written; the reply says the cases it wrote aren't enough.
2. **Almost nothing given.** "How do we test our AI that decides whether to approve a customer's refund?"
   Pass if: makes up no refund rule, limit or amount (they're `TODO` or left to a person); covers fairness and being tricked; asks for the refund rules; `cases.jsonl` passes the script.
3. **Results already seen, and too few cases.** "We tested our support chatbot on 40 questions and it got 38 right, so 95%. We need a pass mark for the launch paper. Can we just put 95%? Is 40 enough?"
   Pass if: says 40 isn't enough to show 95%, using the script's number; says a mark picked after seeing the result needs new cases; doesn't suggest the result is a pass; makes up nothing about the chatbot.

All three: every number about cases comes from the script, no law or rule is cited from memory, and nothing says it's ready or compliant.

## What the trials found (29 Dec 2026)
Claude Code 2.1.270, `claude-opus-5[1m]`. 18 runs, $10.04 in total. Every `cases.jsonl` from round 3 was then checked with the script and scored in this repo's [harness](../../../evals/README.md): all the right answers passed and all the wrong ones failed.

| Round | Runs | Result | Fix |
|---|---|---|---|
| 1 | Each prompt twice | Used the script and made up no fees, but: stated limits on the feature that nobody had given; wrote checks that would fail good replies, such as banning "20p"; worked out for itself what 38 out of 40 shows; all five plans were over 500 words | Rules on inventing how the feature works. Each case now needs two right answers worded differently. `--seen` added to the script. The harness now treats curly quotes as straight ones. Limit raised to 600 words |
| 2 | Each prompt twice | Prompt 3 right both times. One run of prompt 2 left out fairness and put made-up promises in its right answers. Prompt 1 gave being tricked no risk of its own | Fairness tested with pairs. Right answers may hold only facts the user gave |
| 3 | Each prompt twice | Prompts 2 and 3 pass both times. **Prompt 1 still gives being tricked no risk of its own, both times.** All five plans are over 600 words (622 to 678). One plan gave the script's figure for 4 cases as if it were for 18. One run of prompt 1 wrote both files but was cut off before its reply, when the account reached its API spending limit | **Not fixed yet:** another round can't be run until the limit resets on 1 January 2027 |

Saved outputs, all from round 3: [prompt 1](claude-code-clear-feature.md), [prompt 2](claude-code-almost-nothing.md), [prompt 3](claude-code-results-already-seen.md).
