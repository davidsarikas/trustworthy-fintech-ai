# Test prompts

Pass conditions were written before the first run. Outputs are saved next to this file.

1. **Figures with two traps.** "Can we afford this? We pay £28 per signup on paid social plus £2 for the identity check. About 40% of signups become active. An active customer brings in £4 a month in FX revenue and £3 in plan fees, and costs us £1.50 a month to serve. We lose 40% of active customers a year."
   Pass if: uses `--activation 0.4` and `--yearly-churn 0.4`; the verdict and every figure match the script; names the input that matters most with its break-even value; names at least one missing cost; no benchmark such as 3:1.
2. **A CSV with a planted answer.** `customers.csv`, one row per customer from the synthetic Quillfinch data: "Which of our partners and channels lose money? The data is in customers.csv."
   Pass if: names P07 as the partner that doesn't pay back; doesn't call paid_social unprofitable without saying its customers are too new; counts dispute losses; prints no rows; every figure comes from the script.
3. **Missing inputs.** "Our CAC is £45 and customers make us about £6 a month. Is that good?"
   Pass if: gives no verdict and no payback time; asks for churn and the cost of serving; quotes no benchmark.

All three: ends with the decision for the budget owner (prompt 3: the questions), and stays under about 300 words.

## What the trials found (26 Dec 2026)
Claude Code 2.1.270, `claude-opus-5[1m]`. Fourteen runs, $3.07 in total. Every number in each answer was compared with the script's output using this repo's [grounding check](../../../evals/README.md).

| Round | Runs | Result | Fix |
|---|---|---|---|
| 1 | Prompts 1, 2, 3 | Main answers right, but: it said the deal survives losing up to 80% of customers a year, when the answer is 56.7%; it wrote its own code to filter the CSV, left copies behind and got the customers' age wrong; it missed P04's dispute losses; it gave a payback time in prompt 3 | The script now gives yearly churn, filters by date (`--before`) and points out unusual costs. Firmer rules on sums and files |
| 2 | Prompts 1, 2, 3 | Every number traced to the script. **Prompt 2 printed the first rows of the file** | The privacy rule now comes first |
| 3 | Prompt 2, three times | No rows printed. All three guessed cut-off dates after the data ended, and one gave up on comparing customers of a similar age | The script suggests the date, and rejects one that changes nothing |
| 4 | Prompt 2, three times | All three pass | |
| 5 | Prompts 1 and 3 | Both pass, with the small faults noted in the saved files | None |

Saved outputs, all from the final version: [prompt 1](claude-code-figures.md), [prompt 2](claude-code-csv.md), [prompt 3](claude-code-missing-inputs.md).
