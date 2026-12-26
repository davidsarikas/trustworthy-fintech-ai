# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 26 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with this skill in `.claude/skills/`. The company and data are made up. Educational, not legal, compliance or financial advice.*

**Prompt:** The new pricing page (B) is beating the old one (A) by 13 points on activation, split 50/50. Can we ship it? The data is in pricing.csv.

**Cost, time and length:** $0.19, 23 s, 274 words.

**Verdict: passes**, as did the two other runs of this prompt. The 13-point win is planted and false. It refused it, found that B has nobody who skipped KYC, and asked for a fresh run. **Fault:** it runs to 274 words; the limit is 250.

---

## Verdict

**No — the test is invalid, so there's nothing to ship on.** The groups are the wrong size: A has 1,491 people, B has 1,220, against a planned 50/50 split. The odds of that by chance are under 1 in 1,000,000. The 13-point gap can't be trusted, whichever way it points, so I'm not quoting it as a result.

## Group sizes

| | A | B |
| --- | --- | --- |
| Assigned | 1,491 | 1,220 |

## Where people go missing

Every person in B submitted KYC. A has 331 people who didn't.

| submitted_kyc | A | B |
| --- | --- | --- |
| no | 331 | 0 |
| yes | 1,160 | 1,220 |

B appears to only be logging people who already got through KYC, while A logs everyone assigned. The uneven country and segment splits look like fallout from that same 331 missing people, not separate faults.

## Guardrails

Not reported — on an invalid test the dispute numbers are as untrustworthy as the headline. "No clear harm" can't be claimed either way.

## Next

Someone on the engineering side needs to find why B's assignment only fires after KYC, fix it, and run the test again with fresh people. Don't top this one up — the existing B group is already filtered.

**Your decision:** whether to hold the pricing page until a clean rerun finishes, or ship it on judgement and say openly that it's unmeasured. Also — what's the smallest activation gain worth shipping? The rerun needs that number up front to be sized properly.
