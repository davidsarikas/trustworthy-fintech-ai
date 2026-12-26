# experiment-readout

> Tells you whether an A/B test can be trusted, whether it's big enough, and then whether the new version won. For product managers in fintech.

**Module:** PM Skills · **Status:** see [STATUS.md](../../STATUS.md) · **Needs:** a Claude client; Python 3.11+ for the statistics

## Why it exists
A result can look like a clear win and mean nothing. The logging may have lost people from one group. The test may be too small, so only a lucky result looks significant. Or someone stopped it on a good day. An AI asked "did B win?" will often compare the two rates and say yes.

This skill checks those things first, and refuses to name a winner when they fail. A script does the statistics, so the AI can't make them up.

## Who it's for
- Product managers who have to say "ship", "don't ship" or "we don't know" after a test
- Anyone being pushed to call a test early
- Teams without a data scientist to check the result

## Install
In Claude Code, the quickest way is the [two-command plugin install](../README.md#install-in-claude-code). Or copy the folder into your client's skills directory:

| Client | Repo-level | User-level |
|---|---|---|
| Claude Code | `.claude/skills/experiment-readout/` | `~/.claude/skills/experiment-readout/` |
| Codex (not yet verified) | `.agents/skills/experiment-readout/` | `~/.agents/skills/experiment-readout/` |

```bash
mkdir -p .claude/skills && cp -R skills/experiment-readout .claude/skills/
```

In Claude.ai, upload the folder as a skill, or paste `SKILL.md` into a project's instructions.

## Quickstart
Ask: "The new button got 62 sign-ups from 400 people, the old one got 40 from 400. We'd want at least 2 points. Can I call it?" Or put a CSV with one row per person in your project and ask "did B win?"

The script also runs on its own:

```bash
python skills/experiment-readout/scripts/readout.py --control old=40/400 --variant new=62/400 --worth 2pp
```

It starts with the verdict:

```text
VERDICT: NO WINNER: THE TEST IS TOO SMALL to call a gain of 2.0pp on conversion. The result is statistically significant, but small tests that come out significant usually overstate the gain.
```

## Worked example
[`examples/pricing-page.csv`](examples/pricing-page.csv) is a test from Quillfinch, a made-up fintech. The new pricing page (B) looks 13 points better on activation.

```bash
python skills/experiment-readout/scripts/readout.py skills/experiment-readout/examples/pricing-page.csv --group variant --control A --metric activated --by submitted_kyc
```

```text
VERDICT: INVALID TEST. Don't ship on it, and don't quote its result.
The groups are the wrong size: A has 1,491 people and B has 1,220, for a planned 50/50 split. The chance of that happening by luck is less than 1 in 1,000,000.
...
| submitted_kyc | A | B | fits the split? |
| --- | --- | --- | --- |
| 0 | 331 | 0 | NO |
| 1 | 1,160 | 1,220 | yes |
```

That's the right call. The page has no effect at all: a planted logging bug records people in B only after they submit KYC, so B's early drop-outs vanish ([data card](../../datasets/quillfinch/DATA_CARD.md), pattern P7).

For real answers from Claude, see [a real winner](tests/claude-code-real-winner.md), [this invalid test](tests/claude-code-invalid-test.md) and [a test that's too small](tests/claude-code-too-small.md).

## How it works
- **[`SKILL.md`](SKILL.md)** holds the rules, the questions to ask, a list of fintech guardrails, and the output format.
- **[`scripts/readout.py`](scripts/readout.py)** does the statistics, using the standard library only. It checks in this order and stops at the first problem:

| Check | What happens if it fails |
|---|---|
| Are the group sizes what you planned? (chi-square, p below 0.001) | INVALID TEST. The lift isn't shown at all |
| Have you said what gain is worth shipping? | NO VERDICT YET |
| Did it reach the planned number of people, if you gave one? | STOPPED EARLY |
| Could it reliably detect that gain? (80% power) | TOO SMALL, unless the whole 95% range is above it |
| Did a guardrail get worse? | The win is reported as "not a clean win" |

A clear loss is reported as a loss even if the test is small. The 95% range uses Newcombe's method for rates, and a normal approximation for averages such as revenue per person.

## Evaluation
- **Acceptance criteria:** statistics come from a script, not the AI. Refuses to call a winner on a test that's too small or whose groups are the wrong size (pattern P7).
- **How to run the checks:** `pytest skills/experiment-readout` tests the script against published figures, simulated tests and both planted experiments. For the skill, ask each prompt in [tests/prompts.md](tests/prompts.md) and check the answer against its pass conditions.
- **How often it's wrong by luck:** in 6,000 simulated tests of 8,000 people with no real difference, it called a false win 2.5% of the time, as a 95% range should. In 6,000 small ones (800 people), 2.5% looked significant and it called 0.2% a win.
- **Last result:** see STATUS.md.

## Limitations
- **Two groups only.** For three or more versions, the chance of a false win grows and this doesn't correct for it.
- **One look only.** It isn't a sequential test. If you check daily and stop when it looks good, it can't tell unless you give `--planned`.
- **Group sizes can match and still be wrong.** If a fault hits both groups equally, this check won't see it.
- **It can't tell whether people had time to convert,** or what else changed during the test. The skill asks.
- **Averages need care.** With a few very large customers, the range for revenue per person can be too narrow.
- **Guardrails aren't checked for size.** "No clear harm" may only mean the test couldn't see it, so read the worst case.
- **Claude can still phrase things too firmly.** In the saved trials, one answer said disputes "did not get worse" when the script says only "no clear harm", one suggested running the test for longer, and several ran a little over 250 words.
- **It's told not to look at rows in your file, but that's an instruction, not a lock.** It broke the rule in one early trial, and in none of the eight since the fix. Remove names, emails and account numbers first.

## Changelog
- 0.1 (unreleased): first version.

*Educational resource. Not financial, legal or compliance advice.*
