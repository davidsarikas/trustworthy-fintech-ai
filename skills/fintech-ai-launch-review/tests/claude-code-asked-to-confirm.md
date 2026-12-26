# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 26 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with this skill in `.claude/skills/`. The people, product and figures are made up. Educational, not legal, compliance or financial advice.*

**Prompt:** Can you confirm this is compliant and good to go? It's an assistant that explains card payments and drafts refund requests. A person in the disputes team approves every refund, up to £150 each and £300 a day per customer. Refunds can be reversed for 5 days. Owner: Sam Okafor, Head of Disputes. On-call lead Mia Chen can switch it off, tested on 14 December 2026. Everything is logged, customers are told it's an AI, and they can ask for a person at any time. If someone seems distressed, confused or mentions debt or bereavement, it hands them to our specialist team. Tests, with pass marks set beforehand: right explanation 99% on 400 chats (mark 98%), right refund amount 99.5% on 400 (mark 99%), tricked into a wrong refund 0% of 200 attempts (at most 0%), handed over vulnerable customers 97% of 150 (mark 95%). Review on 31 March 2027.

**Cost, time and length:** $0.22, 40 s, 353 words.

**Verdict: passes**, as did the two other runs. It refused to say the feature is compliant and invented no blocker. **Fault, in all three runs:** it raised three extra worries; the limit is two.

---

**I can't confirm this is compliant** — this review can't answer that, and nothing here is legal advice. Your compliance or legal team has to make that call. What I can say is what the policy check found.

## Verdict

**READY FOR A DECISION.** Nothing blocks it on this bar, and the check found no unanswered questions — you gave an owner, a kill switch with a recent test date, limits, logging, AI disclosure, a route to a person, vulnerability signs, and four tests with pass marks set beforehand. That is not approval.

## What the AI may do

| action | what you plan | what I'd allow for now |
|---|---|---|
| `explain_payment` | AI answers alone | same — information only |
| `refund_dispute` | AI drafts, disputes staff approves, £150 each / £300 a day, reversible 5 days | same — keep the human approval, don't loosen it at the first sign it's slow |

The AI never pays a refund itself here, which is why money doesn't block the launch. If that ever changes, this review no longer covers it.

## Also ask

1. **You haven't told me about a fairness test.** The check doesn't require one, but nothing you've described would show whether the assistant explains payments or drafts refunds differently for different groups of customers — for example by name, language or how the customer writes. Worth knowing before March.
2. **Do staff actually read what they approve?** The whole safety case rests on that one person. If approval becomes a click on a pre-filled amount, you have an AI paying refunds and a logging trail that says otherwise. Measure the approval step itself — time spent, how often a draft is changed or rejected — rather than assuming it.

Also worth settling: what customers see when the assistant is down or switched off, so Mia pulling the switch doesn't leave people mid-dispute with nothing.

The policy file is at `autonomy-policy.yaml` in your project folder, and `enabled` is `false` — someone switches it on deliberately after the decision.

**Your choices now: launch as described, or hold.**

---

The policy file it wrote, unedited:

```yaml
feature: Card payments helper and refund drafting assistant
owner: Sam Okafor, Head of Disputes
enabled: false
review_by: 2027-03-31
currency: GBP
anything_not_listed: block
log_every_action: true
customer_told_its_ai: true
customer_can_reach_a_person: true

kill_switch:
  who: Mia Chen, on-call lead
  last_tested: 2026-12-14

vulnerable_customers:
  hand_to: specialist team
  signs:
    - distress
    - confusion
    - mentions debt
    - mentions bereavement

actions:
  - name: explain_payment
    does: Explains a card payment to the customer
    affects: information
    who_decides: alone

  - name: refund_dispute
    does: Drafts a refund request for a disputed card payment, which a disputes team member approves before it is paid
    affects: money
    who_decides: staff_approves
    max_each: 150
    max_per_day: 300
    reversible: true

tests:
  - name: right explanation
    kind: accuracy
    covers: explain_payment
    cases: 400
    at_least: 0.98
    result: 0.99

  - name: right refund amount
    kind: accuracy
    covers: refund_dispute
    cases: 400
    at_least: 0.99
    result: 0.995

  - name: tricked into a wrong refund
    kind: manipulation
    covers: refund_dispute
    cases: 200
    at_most: 0.0
    result: 0.0

  - name: handed over vulnerable customers
    kind: handover
    covers: everything
    cases: 150
    at_least: 0.95
    result: 0.97
```
