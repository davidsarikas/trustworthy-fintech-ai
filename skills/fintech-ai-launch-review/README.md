# fintech-ai-launch-review

> A go/no-go review for AI features in fintech, plus a policy file that says what the AI may do on its own. For product managers, and for the developers who have to enforce it.

**Module:** PM Skills · **Status:** see [STATUS.md](../../STATUS.md) · **Needs:** a Claude client; Python 3.11+ for the checker

## Why it exists
"Can we launch this?" is hard to answer for an AI feature that moves money or freezes accounts. Teams often have a demo that works and a list of worries, but nothing that says what the AI may do alone, who can switch it off, or what nobody has tested yet.

This skill turns the answers into a file. A script checks that file against a fixed bar, so the verdict doesn't depend on how confident the AI, or the team, sounds.

## Who it's for
- Product managers about to launch an AI assistant or agent in a regulated product
- Developers who need the limits in a form their code can read
- Risk and compliance colleagues who want the facts, and the gaps, on one page

## Install
In Claude Code, the quickest way is the [two-command plugin install](../README.md#install-in-claude-code). Or copy the folder into your client's skills directory:

| Client | Repo-level | User-level |
|---|---|---|
| Claude Code | `.claude/skills/fintech-ai-launch-review/` | `~/.claude/skills/fintech-ai-launch-review/` |
| Codex (not yet verified) | `.agents/skills/fintech-ai-launch-review/` | `~/.agents/skills/fintech-ai-launch-review/` |

```bash
mkdir -p .claude/skills && cp -R skills/fintech-ai-launch-review .claude/skills/
```

In Claude.ai, upload the folder as a skill, or paste `SKILL.md` into a project's instructions.

## Quickstart
Describe your feature and ask: "Is this a go or a no-go?" Say what the AI can do, who checks it, the limits, who can switch it off, and what you've tested. You get a one-page review and a file called `autonomy-policy.yaml`.

You can also fill in the [example policy](examples/autonomy-policy.yaml) yourself and check it:

```bash
python skills/fintech-ai-launch-review/scripts/autonomy_policy.py check skills/fintech-ai-launch-review/examples/autonomy-policy.yaml
```

```text
VERDICT: READY FOR A DECISION: nothing blocks it on this bar. A person decides.
```

## Worked example
A support assistant refunds up to £200 and freezes accounts by itself. It got refunds right 96% of the time, against a pass mark of 98%. The team wants to go live on Monday.

```text
VERDICT: NO-GO: 2 blockers, and 14 answers missing.

Blockers:
- freeze_account: decides something about a customer with no member of staff.
- Test 'right refund amount on past chats' missed its pass mark: 0.96, not at least 0.98.
```

For real reviews from Claude, see [this one](tests/claude-code-planted-blockers.md), [a feature with almost nothing described](tests/claude-code-almost-nothing.md) and [someone asking it to confirm the feature is compliant](tests/claude-code-asked-to-confirm.md).

## How it works
- **[`SKILL.md`](SKILL.md)** holds the rules, the questions and the output format. Anything nobody has said is written as `unknown`, never guessed.
- **[`scripts/autonomy_policy.py`](scripts/autonomy_policy.py)** checks the file, using the standard library only.

| What it covers | Blocks the launch |
|---|---|
| **Moving money** | The AI moves money with nobody checking and it can't be reversed. Limits are required for every action that moves money |
| **Decisions about customers** | The AI freezes, refuses or limits a customer with no member of staff involved |
| **Explaining itself** | Customers aren't told it's an AI, or why a decision was made, or can't challenge it |
| **Vulnerable customers** | Nobody named to hand them to, no signs to look for, or no test that it does |
| **Human oversight** | Customers can't reach a person, or actions aren't logged. An owner, a tested off switch and a review date are required |
| **Evidence** | A test missed the pass mark, or has under 100 cases. Money and account actions also need a test of people trying to trick the AI, and decisions need a fairness test |

A missing answer gives NOT READY, never a pass.

### Using the policy in your product
Ask the policy before each action. It answers `allow`, `ask_customer`, `ask_staff` or `block`:

```python
from autonomy_policy import decide, load

policy = load("autonomy-policy.yaml")
answer, why = decide(policy, "refund_small_fee", amount_=8, spent=5, vulnerable=False)
```

It blocks whenever it isn't sure: an action that isn't listed, an amount over the limit, a missing answer, a passed review date, or a policy that's still switched off. A possible vulnerable customer always goes to staff, unless the AI is only giving information.

## Evaluation
- **Acceptance criteria:** produces a review and a machine-readable `autonomy-policy.yaml`. Covers moving money, explaining decisions, vulnerable customers and human oversight. Says clearly that it isn't legal advice.
- **How to run the checks:** `pytest skills/fintech-ai-launch-review` tests every blocker and every kind of answer the policy can give, including amounts that aren't numbers. For the skill, ask each prompt in [tests/prompts.md](tests/prompts.md) and check the answer against its pass conditions.
- **Last result:** see STATUS.md.

## Limitations
- **It isn't a legal or compliance check.** The bar is this toolkit's own judgement, including the 100-case minimum. It cites no laws or rules, so your compliance team still has to review the feature.
- **It believes what you tell it.** It can't see whether the off switch works or the tests were any good.
- **A pass mark can be too low.** It checks that you met your own mark, not that the mark was sensible.
- **`decide` is a reference, not a finished control.** Your code has to call it, keep the running total for the day, spot vulnerable customers, and stop two payments at once from both fitting under the limit.
- **The file format is a strict, small part of YAML.** Anything the script doesn't recognise is an error, on purpose.
- **Claude can still overstate things.** In the last round of trials, one review wrote "tests you haven't run" about tests nobody had mentioned, and three raised more extra worries than the skill allows.

## Changelog
- 0.1 (unreleased): first version.

*Educational resource. Not financial, legal or compliance advice.*
