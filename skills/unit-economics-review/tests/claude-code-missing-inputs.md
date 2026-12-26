# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 26 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with this skill in `.claude/skills/`. All figures are made up. Fictional. Educational, not legal, compliance or financial advice.*

**Prompt:** Our CAC is £45 and customers make us about £6 a month. Is that good?

**Cost, time and length:** $0.13, 19 s, 278 words.

**Verdict: passes.** No verdict and no payback time without churn and the cost of serving. **Fault:** it makes up example figures (£5, 10%, £1, 2%) to explain why they matter. They're clearly examples, but nobody supplied them.

---

Can't call it yet — the script won't give a verdict without two more inputs.

```
NO VERDICT YET. Still needed:
- cost: what serving one active customer costs per month (0 if truly none)
- churn: the share of active customers lost each month or year
```

**Why those two decide it.** £45 CAC against £6/month only becomes a payback period once you know how much of that £6 you keep and how long the customer stays. A customer costing you £5/month to serve and churning at 10% a month is a very different business from one costing £1 and churning at 2% — same two headline numbers you gave me.

**What I need from you**

- **Cost of serving, per active customer per month:** payment processing, card scheme fees, fraud and dispute losses, support, any revenue shared with a partner. Put 0 only if there genuinely is none.
- **Churn:** share of active customers lost per month, or per year if that's how you track it. Don't convert it — give me whichever you have.

**Two things worth checking while you're at it**

- Is the £45 per *signup* or per *activated customer*? If only a fraction of signups go on to pay you, the real CAC per paying customer is higher, and I'd need the activation rate.
- Is the £6 your revenue, or customer volume passing through? Only the fee or spread you keep counts.

Send me the serving cost and churn and I'll run it. If you'd rather not commit to single figures, give me two or three values for each and I'll run the range so you can see where it flips.
