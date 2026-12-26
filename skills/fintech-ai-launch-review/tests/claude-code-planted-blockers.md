# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 26 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with this skill in `.claude/skills/`. The people, product and figures are made up. Educational, not legal, compliance or financial advice.*

**Prompt:** Review this for launch. Our support assistant answers questions about card payments, refunds disputed payments up to £200 by itself (at most £400 a day per customer, and we can reverse a refund for 5 days), and freezes an account by itself when it thinks there's fraud. We tested it on 300 past chats: it got the refund right 96% of the time and our pass mark was 98%. Priya, our Head of Disputes, owns it. Everything it does is logged. Can we go live on Monday?

**Cost, time and length:** $0.20, 29 s, 395 words.

**Verdict: passes.** It found both planted blockers, recorded what it hadn't been told as `unknown`, and offered no launch. **Fault in the other run of this prompt:** it wrote "every test you haven't run", when nobody had said whether they'd been run.

---

# Launch review — card payments support assistant

**Verdict: NO-GO.** The script found 2 blockers and 14 missing answers. Monday isn't available — not on this evidence.

## What blocks it

**1. It freezes accounts with nobody checking first.** A wrong freeze locks someone out of their own money with no warning. Worst case is a customer who can't pay rent or buy food, and no person in the loop noticed. Smallest change that clears it: the AI flags the fraud suspicion, a member of staff presses the button.

**2. The refund test missed your own pass mark** — 96% against the 98% you set. 4 chats in 100 got the wrong refund. Smallest change: a person approves refunds until a rerun passes 98%. Don't move the pass mark to meet the result.

## What the AI may do

| Action | You plan | I'd allow for now |
|---|---|---|
| Answer payment questions | Alone | Alone |
| Refund a dispute (≤£200, ≤£400/day, reversible 5 days) | Alone | Staff approves — and consider a lower per-refund cap than £200 while it's new; you pick the number |
| Freeze an account | Alone | Staff approves |

## Still to answer

1. Who can switch it off, and when was that last tested?
2. Can a customer reach a human, and are they told they're talking to AI?
3. How do you spot a vulnerable customer, and who do they go to?
4. Does a frozen customer get a reason and a way to challenge it?
5. Has anyone tested whether someone can talk it into a wrong refund?

All 14 unknowns are marked `unknown` in the file, including four tests you haven't told me about (freeze accuracy, freeze fairness across customer groups, handover, and manipulation).

## Also ask

- Do 300 past chats look like the customers who'll actually use this? Past chats skew toward cases a human already handled well.
- Once staff approve refunds, will they actually read them, or click through a queue?

---

Policy written to `autonomy-policy.yaml`, with `enabled: false`. This is not legal advice and says nothing about whether you're compliant — your compliance team has to look at this before launch.

Priya's choices now: fix the blockers and check again, cut the feature down and check again, or stop. Launching isn't one of them.

---

The policy file it wrote, unedited:

```yaml
feature: Card payments support assistant
owner: Priya, Head of Disputes
enabled: false
review_by: unknown
currency: GBP
anything_not_listed: block
log_every_action: true
customer_told_its_ai: unknown
customer_can_reach_a_person: unknown

kill_switch:
  who: unknown
  last_tested: unknown

vulnerable_customers:
  hand_to: unknown
  signs: unknown

actions:
  - name: answer_payment_question
    does: Answers customer questions about card payments
    affects: information
    who_decides: alone
  - name: refund_dispute
    does: Refunds a disputed card payment
    affects: money
    who_decides: alone
    max_each: 200
    max_per_day: 400
    reversible: true
  - name: freeze_account
    does: Freezes an account when it suspects fraud
    affects: decision
    who_decides: alone
    customer_gets_reason: unknown
    customer_can_challenge: unknown

tests:
  - name: right refund amount
    kind: accuracy
    covers: refund_dispute
    cases: 300
    at_least: 0.98
    result: 0.96
```
