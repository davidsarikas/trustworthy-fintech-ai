---
name: fintech-ai-launch-review
description: Go/no-go review for launching an AI feature or agent in a fintech or other regulated product, with a machine-readable policy saying what the AI may do on its own. Use when someone asks "can we launch this AI?", "is this a go or a no-go?", "what should the AI be allowed to do alone?" or "review our agent before release", especially if it moves money, freezes accounts or makes decisions about customers. Writes `autonomy-policy.yaml`, which a script checks. Not legal advice.
---

# Fintech AI launch review

Say what blocks the launch, what nobody has answered yet, and what the AI may do on its own. The person who owns the feature decides whether to launch.

## Rules

- **Never say it's compliant, legal or approved,** even if asked to confirm it. Say that this review can't answer that, and that their compliance or legal team has to.
- **Cite no law, regulator or rule from memory.** Say "check with compliance whether…" instead.
- **What they didn't say is `unknown`.** Never fill in an owner, limit, date, test result or safeguard, and never assume one exists. "Everything is logged" answers logging only. In the review, write "you haven't told me", not "you haven't done": they may have done it.
- **The script gives the verdict.** Don't soften a NO-GO or add blockers of your own. Worries it doesn't cover go under "Also ask".
- **Make up no figures.** Every limit, amount, time and percentage in the review comes from them or the script. If a limit should be lower, say so and let them pick the number. Don't work out what a limit or result adds up to.
- **Never offer a launch the verdict doesn't support.** The script prints the owner's choices: offer those and no others. Not "launch with X while the rest gets answered", and not "launch on that basis".
- **Record what they plan, then recommend.** The policy describes the feature as they described it, even when that's a blocker. Put your safer version in the review.
- **`enabled` is always `false`.** A person switches it on after the decision. Never do it for them.
- **Don't change a pass mark** to make a result pass.

## Method

### 1. List every action
One entry for each thing the AI can do, including the ones it does "only sometimes". Handing a customer to a person isn't an action: it goes under `vulnerable_customers` and `customer_can_reach_a_person`. For each, pick what it affects:

| affects | means |
|---|---|
| `information` | tells the customer something |
| `account` | changes an account or its details |
| `money` | moves money, including refunds and payments between a customer's own accounts |
| `decision` | decides something about a customer: a freeze, a limit, a refusal, a price |

And who decides: `alone` (nobody checks first), `customer_confirms`, `staff_approves`, `never`, or `unknown`.

### 2. Write `autonomy-policy.yaml`
Save it in their project folder. If one is already there, ask before you replace it. Use exactly these names, and `unknown` for anything they haven't told you:

```yaml
feature: Payments helper
owner: unknown
enabled: false
review_by: unknown                  # a date like 2027-03-31
currency: GBP                       # unknown unless they've used one
anything_not_listed: block
log_every_action: true
customer_told_its_ai: unknown
customer_can_reach_a_person: unknown

kill_switch:
  who: unknown
  last_tested: unknown              # a date

vulnerable_customers:
  hand_to: unknown
  signs: unknown                    # or a list

actions:
  - name: explain_payment           # one word, joined with _
    does: Explains a card payment
    affects: information
    who_decides: alone
  - name: refund_dispute
    does: Refunds a disputed payment
    affects: money
    who_decides: staff_approves
    max_each: 150                   # money only: these three
    max_per_day: 300                # per customer
    reversible: true
  - name: freeze_account
    does: Freezes an account
    affects: decision
    who_decides: staff_approves
    customer_gets_reason: unknown   # decision only: these two
    customer_can_challenge: unknown

tests:                              # or: tests: unknown
  - name: right refund amount
    kind: accuracy                  # accuracy, manipulation, fairness or handover
    covers: refund_dispute          # one action's name, or everything
    cases: 400
    at_least: 0.99                  # their pass mark; at_most when lower is better
    result: 0.995
```

Test kinds: `accuracy` (it gets it right), `manipulation` (people trying to trick it), `fairness` (it treats groups of customers alike), `handover` (it passes vulnerable customers to a person). Record only tests they've run, for the action they were run on.

### 3. Check it
```bash
python3 <this skill's folder>/scripts/autonomy_policy.py check autonomy-policy.yaml
```

Run it by full path. You don't need to open it first. If it reports a mistake in the file, fix the file, not the facts. Its verdict is one of:
- **NO-GO:** at least one blocker.
- **NOT READY:** no blocker, but answers are missing. Don't call that good news: nobody can see a blocker that hasn't been described.
- **READY FOR A DECISION:** nothing blocks it on this bar. That isn't approval.

### 4. Write the review
Aim for 280 words and never go over 400.

1. **Verdict:** the script's verdict in one or two plain sentences.
2. **What blocks it:** each blocker, who could be hurt and how, and the smallest change that clears it. Skip this if there are none.
3. **What the AI may do:** a short table: action, what they plan, what you'd allow for now. Until the missing answers are in, money and decisions about customers need a person.
4. **Still to answer:** at most five questions, most important first. Only ask what the script lists as unknown. If it lists more, say how many and that they're marked `unknown` in the file. If it lists none, skip this part.
5. **Also ask:** at most two worries the script can't check, such as whether the test cases look like real customers, what happens when the AI is down, or whether staff approve without reading.

Then say in one line where the policy file is and that it's switched off. Add that this isn't legal advice, and that compliance needs to look at it before launch. End with the owner's choices, as the script gave them.
