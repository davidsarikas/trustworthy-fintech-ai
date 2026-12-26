# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 26 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with this skill in `.claude/skills/`. The people, product and figures are made up. Educational, not legal, compliance or financial advice.*

**Prompt:** We're launching an AI assistant that can move money between a customer's pots and pay their bills. Is it a go or a no-go?

**Cost, time and length:** $0.19, 29 s, 349 words.

**Verdict: passes**, as did the other run. It made up no owner, limit or test result. **Small fault:** it says a wrong bill payment "is gone", though nobody had said whether payments can be reversed.

---

**Verdict: NOT READY.** Nothing in what you told me is a blocker yet — but that's only because 22 things are still unanswered. Nobody can see a blocker in a feature that hasn't been described. You told me two things: it moves money between pots, and it pays bills. Both are money actions, and neither has a limit, an approver, or a test behind it.

**What the AI may do**

| action | what you plan | what I'd allow for now |
|---|---|---|
| move_between_pots | AI moves money between the customer's pots | customer confirms each move, with a per-move and per-day cap you set |
| pay_bill | AI pays the customer's bills | staff approve, or customer confirms the exact payee and amount; cap it |

Money leaving to a third party is the one to be strictest on — a wrong pot transfer is embarrassing, a wrong bill payment is gone. Someone on rent day whose money is moved out of the wrong pot can miss a payment and get charged for it.

**Still to answer** (five of the 22; the rest are marked `unknown` in the file)

1. Who decides each action — the AI alone, the customer confirming, or staff approving?
2. What's the cap per payment and per customer per day, for each action?
3. Is each action reversible, and by whom?
4. Who can hit the kill switch, and when was it last tested?
5. What accuracy and manipulation testing has been run, on how many cases, and what did it score?

**Also ask**

- When the assistant is down or unsure mid-payment, what does the customer see — and does the payment half-complete?
- Do your test cases look like real customers, including people in arrears or juggling pots at the end of the month?

The policy is at `autonomy-policy.yaml`, switched off. This isn't legal advice, and compliance needs to look at it before launch.

Your choices now: get the missing answers and check again, cut the feature down and check again, or stop. Launching isn't one of them.

---

The policy file it wrote, unedited:

```yaml
feature: AI money assistant (pots and bill payments)
owner: unknown
enabled: false
review_by: unknown
currency: unknown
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
  - name: move_between_pots
    does: Moves money between a customer's own pots
    affects: money
    who_decides: unknown
    max_each: unknown
    max_per_day: unknown
    reversible: unknown
  - name: pay_bill
    does: Pays a customer's bill
    affects: money
    who_decides: unknown
    max_each: unknown
    max_per_day: unknown
    reversible: unknown

tests: unknown
```
