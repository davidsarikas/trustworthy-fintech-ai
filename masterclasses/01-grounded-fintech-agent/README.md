# Masterclass 01: build a grounded fintech agent

> In about 90 minutes, go from a fresh clone to an AI growth analyst whose every number is checked against the data it was given. For product leaders and AI builders who want to see how "numbers come from tools, not tokens" works in practice.

**Module:** Product AI Masterclasses · **Status:** see [STATUS.md](../../STATUS.md) · **Needs:** Python 3.11+ and git. Checkpoint 8 alone needs Claude API access and is billed.

## Why it exists
An AI analyst that gets the story right but one number wrong is worse than no analyst: someone will repeat the number. This masterclass builds the defence from the bottom up: a synthetic company with known answers, a read-only data server, a check that rejects any number no tool returned, and an agent evaluated against all three. Every checkpoint has an expected output you can compare with your own.

## Who it's for
- Product leaders who want to judge AI analytics tools by how they fail, not by demos
- AI builders who want a working pattern for grounding, tool use and evals they can copy

## What you'll build

```mermaid
flowchart LR
  D[Quillfinch dataset] --> S[fintech-data MCP server]
  K[growth-diagnosis skill] --> A[growth-analyst agent]
  S --> A
  A --> R[answer + every tool result]
  R --> G[grounding check]
  G --> H[eval report]
```

## Checkpoints

Run every command from the repo root. Times are a guide; the 90-minute total hasn't yet been timed by a tester new to the repo.

### 0. Set up (10 min)
```bash
git clone https://github.com/davidsarikas/trustworthy-fintech-ai.git
cd trustworthy-fintech-ai
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -U pip && python -m pip install --group dev
python -m pip list | grep -E "^(mcp|pytest) "
```
**Expected:** two lines, showing `mcp` at `2.4.0` and `pytest` at `9.2.0`. If `--group` isn't recognised, your pip is older than 25.1: the upgrade on the line above fixes it.

### 1. Make the company (5 min)
```bash
python datasets/quillfinch/generate.py --seed 42
pytest datasets
```
**Expected:** eight tables, including `customers  31,277 rows` and `transactions  299,087 rows`, then `14 passed`. One of those tests hashes every output file, so a pass means you have byte-for-byte the same company as everyone else.

### 2. Read the exam (10 min)
Open [`datasets/quillfinch/DATA_CARD.md`](../../datasets/quillfinch/DATA_CARD.md) and find pattern **P2**: from week 40, a paid_social push brings in low-intent signups, while every channel's own activation rate stays the same. Overall activation falls, but onboarding hasn't got worse. It's a **mix shift**.

Also read **A1**: the last two signup cohorts look terrible only because they haven't had time to convert.

**Expected:** you can say in one sentence why "activation got worse" is the wrong conclusion. These planted patterns are the answers the agent is marked against, and the agent never sees this file.

### 3. Ask the data server (10 min)
```bash
python masterclasses/01-grounded-fintech-agent/ask_server.py
```
This starts the read-only MCP server and calls three of its tools over stdio, exactly as an agent does.

**Expected:**
```
activation: 0.4151 -> 0.3526 change -0.0625
decomposed: change -0.0624 mix -0.0611 rate -0.004
bad input rejected: True
```
You'll also see a log line about `made_up_metric`: the server rejecting bad input and listing what's allowed.

Read the second line: almost all of the fall is the **mix** effect. That's P2, found from the data alone. Then notice the first two lines disagree in the fourth decimal place (`-0.0625` against `-0.0624`), because each tool rounds its own result. This is why the agent quotes a tool's figure exactly and never works one out itself.

### 4. Catch a made-up number (10 min)
```bash
python masterclasses/01-grounded-fintech-agent/catch_a_fabrication.py
```
**Expected:**
```
passed: False
ungrounded: ['9,000']
```
The answer quoted `0.4151`, `0.3526`, `15%` and `9,000`. The first three trace to the tool result (`15%` is the returned `-0.1506` as a percentage). No tool returned 9,000, so the check fails the answer. Read [`evals/grounding.py`](../../evals/grounding.py) to see how it handles percentages, rounding and thousands separators.

### 5. Score some runs (10 min)
```bash
python evals/harness.py --cases evals/examples/cases.jsonl --runs evals/examples/runs.jsonl --min grounding=1.0
echo $?
```
**Expected:** a report with `grounding | 2/3 | 67% | 100%`, the failure `kyc-approvals grounding: ungrounded: 240`, and exit code `1`. These runs are hand-written, and one plants a number on purpose. A missed threshold fails the command, so it can gate a CI job.

### 6. Meet the agent (15 min)
Read [`agents/growth-analyst/growth_analyst.py`](../../agents/growth-analyst/growth_analyst.py). Three things to find:
- the system prompt is [`skills/growth-diagnosis/SKILL.md`](../../skills/growth-diagnosis/SKILL.md) plus a short rules block, so the method lives in one place;
- the tools come from the MCP server, so there's no second copy of any calculation;
- every tool result is kept in the run record, which is what makes step 4's check possible afterwards.

```bash
pytest agents/growth-analyst
```
**Expected:** `6 passed`, with no API key. A scripted model drives the real MCP server, and one test re-scores a recorded live run.

### 7. Replay a real run (5 min)
```bash
E=agents/growth-analyst/evals
python evals/harness.py --cases $E/cases.jsonl --runs $E/runs.jsonl \
  --min grounding=1.0 --min regex=1.0 --min not_contains=1.0
```
**Expected:** `grounding | 3/3 | 100%`, `regex | 5/5 | 100%`, `not_contains | 3/3 | 100%`, cost per task `$0.1368 mean`, latency `35745 ms median`, exit code `0`.

Then open `$E/runs-1.md`: the first live run **failed** grounding on one number, and [STATUS.md](../../STATUS.md) records why and what changed. A failed run, kept and explained, is part of the evidence.

### 8. Optional: ask it yourself (10 min, billed)
```bash
python -m pip install --group agent
ant auth login   # or set ANTHROPIC_API_KEY
python agents/growth-analyst/growth_analyst.py ask "Activation dropped from around week 40. Is onboarding getting worse?"
```
`ant` is Anthropic's CLI ([install](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)); `ant auth login` signs in to a Claude Console account, which is separate from claude.ai. Usage is billed to that Console organisation: the recorded runs averaged about $0.13 a question.

**Expected:** not a fixed text, because model output varies. Look for: a mix shift named as the cause, paid_social named as the channel, and figures you can find in the tool results. To score your own runs, use `growth_analyst.py eval --out my-runs.jsonl`.

### 9. Your turn
Add a fourth case to a copy of `agents/growth-analyst/evals/cases.jsonl`, aimed at pattern **P1** from a different angle, or at a pattern of your choice. Then run the harness against the recorded runs. **Expected:** `runs missing: 1` and exit code `1`, because the harness won't let an unanswered case pass silently.

## How it works
Each piece lives in its own folder and has its own README: the dataset in `datasets/quillfinch`, the server in `mcp/fintech-data`, the method in `skills/growth-diagnosis`, the agent in `agents/growth-analyst`, and the grounding check and harness in `evals`. This masterclass adds only two small scripts, and [`test_masterclass01.py`](test_masterclass01.py) checks their expected output in CI, so the checkpoints can't drift from the code.

## Evaluation
- **Acceptance criteria:** a tester new to the repo completes it from a fresh clone, and every checkpoint has a verifiable expected output.
- **How to run:** `pytest masterclasses` checks checkpoints 3 and 4; the others print their expected output when run.
- **Last result:** see STATUS.md.

## Limitations
- Checkpoints 2, 6 and 9 are read and judged by you, not checked by a script.
- Checkpoint 8 can't have a fixed expected output; it gives what to look for instead.
- Everything runs on one synthetic company. The pattern carries over to real data, but the expected outputs don't.

## Changelog
- 0.1 (unreleased): first version.

*Educational resource. Not financial, legal or compliance advice.*
