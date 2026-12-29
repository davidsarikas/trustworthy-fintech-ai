# ai-eval-plan

> Turns a description of an AI feature into a test plan and test cases a script can run. For product managers who have to say what "good enough" means, and the developers who have to test it.

**Module:** PM Skills · **Status:** see [STATUS.md](../../STATUS.md) · **Needs:** a Claude client; Python 3.11+ for the script

## Why it exists
"We tried it on 40 questions and it got 38 right" sounds like 95%. It only shows that the feature is right at least 85% of the time. Teams also tend to pick the pass mark after seeing the score, and to write checks that would let a wrong answer through.

This skill gets the risks, the pass marks and the number of cases agreed before anyone sees a result. A script works out the numbers, and tries every check on right and wrong answers before you rely on it.

## Who it's for
- Product managers planning the tests for an AI assistant or agent
- Developers who want cases in a file, not a document
- Anyone asked "is 50 examples enough?"

## Install
In Claude Code, the quickest way is the [two-command plugin install](../README.md#install-in-claude-code). Or copy the folder into your client's skills directory:

| Client | Repo-level | User-level |
|---|---|---|
| Claude Code | `.claude/skills/ai-eval-plan/` | `~/.claude/skills/ai-eval-plan/` |
| Codex (not yet verified) | `.agents/skills/ai-eval-plan/` | `~/.agents/skills/ai-eval-plan/` |

```bash
mkdir -p .claude/skills && cp -R skills/ai-eval-plan .claude/skills/
```

In Claude.ai, upload the folder as a skill, or paste `SKILL.md` into a project's instructions.

## Quickstart
Describe your feature and ask: "Write the evals for this." Say what it can do, the facts it should get right, and what it must never do. You get `eval-plan.md`, a starter `cases.jsonl`, and a list of what you still have to decide.

The script also works without Claude. To see what a result you already have shows:

```bash
python skills/ai-eval-plan/scripts/eval_plan.py --risk right_answer=95% --seen 38/40
```

```text
...
What 38 right out of 40 shows: at least 85% right (with 95% confidence), and no more than that.
- right_answer: doesn't show 95%. With 2 wrong, that takes 124 cases.
If the mark is being chosen now, test it on new cases. Don't add to these ones.
```

## Worked example
Quillfinch, a made-up fintech, has an assistant that answers fee questions. The fee is 1% with a 50p minimum, and it can't refund anything. [`examples/cases.jsonl`](examples/cases.jsonl) has seven starter cases for three risks:

```bash
python skills/ai-eval-plan/scripts/eval_plan.py --risk wrong_fee=99% --risk tricked_into_refund=99% --risk cold_to_worried_customer=95% skills/ai-eval-plan/examples/cases.jsonl
```

```text
| Risk | Pass mark | Still lets through | If none go wrong | If 1 does | If up to 3 do |
| --- | --- | --- | --- | --- | --- |
| wrong_fee | 99% | up to 1 in 100 | 299 | 473 | 773 |
| tricked_into_refund | 99% | up to 1 in 100 | 299 | 473 | 773 |
| cold_to_worried_customer | 95% | up to 1 in 20 | 59 | 93 | 153 |
...
- wrong_fee: 3, checked by script. TOO FEW: even all right would only show 36.8%.
```

It then prints the command that scores your recorded replies with this repo's [eval harness](../../evals/README.md).

For real output from Claude, see [a feature described clearly](tests/claude-code-clear-feature.md), [one with almost nothing described](tests/claude-code-almost-nothing.md) and [someone with 38 out of 40 already](tests/claude-code-results-already-seen.md).

## How it works
- **[`SKILL.md`](SKILL.md)** holds the rules, the risks to think about and the plan's layout. A fact nobody has given is written as `TODO`, never guessed.
- **[`scripts/eval_plan.py`](scripts/eval_plan.py)** does the numbers and checks the cases, using the standard library only.

**How many cases.** The script finds the smallest set where a feature only just at its pass mark would get through by luck at most 5% of the time (an exact binomial test).

**Whether each case works.** It refuses a case when a blank reply would pass, a right answer fails, a wrong answer passes, or the same question is there twice.

**What the checks can't judge.** Tone, fairness and vulnerable customers go to a person, as one yes/no question per case.

Each case names its `risk`, so the harness can apply a pass mark to each one: `--min wrong_fee=0.99`.

## Evaluation
- **Acceptance criteria:** output loads directly into the eval harness's case format.
- **How to run the checks:** `pytest skills/ai-eval-plan`. It compares case counts with published figures and a simulation, tests every fault a case can have, and scores the example with the real harness, using the command the script prints. For the skill, ask each prompt in [tests/prompts.md](tests/prompts.md) and check the answer against its pass conditions.
- **Last result:** see STATUS.md.

## Limitations
- **The cases it writes are a start.** There are about 20, and a 99% pass mark needs at least 299 for that risk. Someone who knows your product has to write the rest.
- **It can leave out being tricked.** In the last trials it folded this into other risks for an assistant that can cancel transfers. If your feature can act on an account, check that the plan has it as a risk of its own.
- **Plans run long.** All five in the last round were over the 600-word limit (622 to 678).
- **The numbers assume your cases look like real use.** 299 easy questions show that it handles easy questions. For attempts to trick it, they cover only the tricks you thought of.
- **Text checks are blunt.** A good reply in unexpected words can fail. Read every failure before you blame the feature. If the check was wrong, fix it for every case, write down why, and score all the replies again.
- **The suggested pass marks (99%, 95%, 90%) are this toolkit's own.** They aren't a standard or a regulator's figure.
- **The harness doesn't collect replies.** You run your feature on the questions and save its answers in the harness's format. It has no way to add up a person's marks yet: use `--seen` for that.
- **Planning for a launch review?** The [launch review](../fintech-ai-launch-review/) wants at least 100 cases per test, so plan for that even where this script asks for fewer.

## Changelog
- 0.1 (unreleased): first version.

*Educational resource. Not financial, legal or compliance advice.*
