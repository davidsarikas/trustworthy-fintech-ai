---
name: unit-economics-review
description: Work out whether a customer, segment, partner or product makes money after what it cost to win them, for fintech products. Use when someone asks "do these customers pay back?", "what's our CAC, LTV or payback?", "which partners or channels lose money?" or "can we afford this acquisition cost?", or shares revenue and cost figures or a CSV export. A script does the sums, checks how long payback takes, and shows which assumption would change the answer.
---

# Unit economics review

Say whether each customer earns back what they cost, how soon, and which assumption the answer depends on. The person who owns the budget decides what to do about it.

## Rules

- **Never look at rows in their file.** Rows may hold personal data. No `head`, `cat`, `Read` or preview of a CSV, not even one line to see the header. Your first command on the file is the script, which lists the columns safely.
- **The script does every sum.** Quote its figures, rounded if you like. Never work out a ratio, difference, total or share yourself, not even an easy one, and not to show why a sum would be misleading. That includes turning a monthly rate into a yearly one, or calling something "half", "3x" or "a 90% cut". If you need a figure it didn't print, run it again with different inputs.
- **No invented inputs.** Costs, churn, revenue and benchmarks come from the person or their file. If one is missing, ask, or say the verdict needs it. Never fill a gap with an industry average or a figure from memory.
- **Don't use rules of thumb as proof.** "LTV should be three times CAC" isn't evidence. The script's verdict and break-even values are.
- **So far isn't for ever.** A CSV shows what has been earned to date. A forecast assumes today's churn and revenue continue. Say which one you're giving.
- **Leave their files alone.** Don't write your own code to filter, copy or total a CSV. The script's options cover it.

## Method

Run the script by full path. You don't need to open it first, and don't write your own version.

### 1. Agree what counts
Check the lines below against what they gave you. Name the ones that apply to their product and are missing. Leaving out a cost is the most common way to get this wrong.

- **Revenue:** currency spread, transfer fees, card interchange, plan fees, interest on balances, lending interest.
- **Cost of serving:** payment processing, liquidity, card scheme fees, fraud and dispute losses, credit losses, rewards, support, revenue shared with a partner.
- **Cost of winning:** marketing, partner payments, sign-up bonuses, identity checks. Identity checks are paid for people who fail them too.

Watch for two mix-ups:
- **Cost per signup isn't cost per customer.** If only some signups become active, pass `--activation`.
- **Volume isn't revenue.** Money moved through the product belongs to customers. Only the fee or spread counts.

### 2a. They gave figures
These numbers are only an example:

```bash
python3 <this skill's folder>/scripts/unit_economics.py --cac ads=28 --cac kyc=2 --activation 0.4 --revenue fx=4 --revenue plan=3 --cost processing=1.5 --churn 0.05
```

- `--revenue` and `--cost` are per **active** customer per **month**. Name each line, and repeat the flag for more, so the script can test each one.
- `--churn` is the share lost per month. For a yearly figure use `--yearly-churn`; don't divide it yourself.
- `--months` is how far ahead to count (36 unless they say). Use their payback target if they gave one.
- **Something's missing:** leave it out, and the script lists what it needs. Ask for that and stop. Don't guess it, and don't give a rough payback time from what you have. You may offer to run a few values they choose.

### 2b. They gave a CSV
Start with the first command below, not with `head`. It shows the column names and types.

```bash
python3 <this skill's folder>/scripts/unit_economics.py data.csv
python3 <this skill's folder>/scripts/unit_economics.py data.csv --by partner --when signup_date --cac acquisition_cost --revenue fx_revenue --revenue plan_fees --cost transaction_costs --cost dispute_losses
```

- One row per customer works best. If each row is already a group, add `--count` with the column that holds the number of customers.
- Always pass `--when` if there's a signup date. Newer customers have had less time to earn, and the script flags the groups that are too new to compare. If it flags any, run every split again with the `--before` date it suggests, and base the verdict on that.
- Run it once for each split that matters, such as partner, channel, segment or plan.
- Report every `STANDS OUT` line: it means one group has an unusual cost, such as fraud losses, even if that group still pays back.
- "Earned so far, each" is the most you could have paid to win one of those customers. Use it to say whether a cheaper deal could fix a group.

### 3. Read the verdict, then the assumption that matters
- **Loses money on every active customer:** say so first. More growth makes it worse, so the cost of winning them isn't the problem.
- **Never pays back, or not in time:** give the break-even values. Say which single change would fix it and which can't.
- **Pays back but fragile:** name the input that tips it, and how close it is to its break-even value.
- **Pays back and holds up:** say what it leaves out.

For the input that matters most, say how to check it: where the number would come from, and who would know.

## Output

1. **Verdict:** one or two sentences a busy person can repeat.
2. **The figures:** a short table, copied from the script.
3. **What it depends on:** the one or two inputs that matter most, each with its break-even value and how to check it. From a CSV, use the groups that are too new and any cost that stands out.
4. **What's missing:** costs or revenue lines not included, and which way each would push the answer.

End with the decision the budget owner has to make. Aim for 220 words and never go over 300. In the table, include only the rows and columns the verdict needs.
