# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 26 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with this skill in `.claude/skills/`. All figures are made up. Fictional. Educational, not legal, compliance or financial advice.*

**Prompt:** Which of our partners and channels lose money? The data is in customers.csv.

**Cost, time and length:** $0.19, 24 s, 288 words.

**Verdict: passes**, as did the two other runs of the same prompt on this version. It found P07 (planted), saw that paid_social was only new, and reported P04's dispute losses (planted). It printed no rows. **Faults:** "cut P07 or kill it" is blunter than the skill asks for, since the decision belongs to the budget owner. "Barely transact" is a guess: the file has no transaction counts. `customers.csv` was built from the synthetic Quillfinch dataset (seed 42).

---

**Verdict:** On mature customers, no channel loses money — paid_social only looked bad because its customers are much newer. One partner does lose money: P07 earns 8.12 against 95.00 paid to win each, and that holds even at 272 days.

**The figures** (signups before 2025-07-06, so every group has had time to earn):

| partner | customers | cost to win, each | earned so far, each | earned per 1.00 spent |
| --- | --- | --- | --- | --- |
| P07 | 308 | 95.00 | 8.12 | 0.09 |
| P05 | 299 | 40.00 | 78.21 | 1.96 |
| P03 | 327 | 60.00 | 165.06 | 2.75 |

| channel | cost to win, each | earned so far, each | earned per 1.00 spent |
| --- | --- | --- | --- |
| paid_social | 28.00 | 43.56 | 1.56 |
| paid_search | 42.00 | 72.24 | 1.72 |

**What it depends on:**
- **P07's 95.00 fee.** Break-even is what those customers actually earn: 8.12 each. No fee renegotiation gets there — the customers barely transact. Ask partnerships what P07 promised and what their customers were meant to do.
- **Paid_social's recency.** On all 9,753 it reads 16.28 earned against 28.00; on the mature 2,379 it reads 43.56. Confirm with the growth owner that recent paid_social signups look like the older ones.
- **P04 dispute losses** take 12.5% of its revenue against 1.0% overall. It still pays back, but ask risk why.

**What's missing:** no support, fraud-screening, KYC-fail or failed-signup costs; all push every group down. No churn, so this is earned-to-date, not a forecast.

Decision: cut P07 or kill it. Paid_social needs no action.
