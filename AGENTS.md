# AGENTS.md

These are the canonical instructions for any coding agent (Codex, Claude Code or others) working in this repo. `CLAUDE.md` imports this file, so put the rules here and don't duplicate them there.

## What this repo is

**Trustworthy Fintech AI** is David Sarikas's open-source hub of evaluated, human-in-the-loop AI agents, evals, skills and playbooks for regulated retail fintech. Its premise: fintech AI fails by stating **wrong numbers** or saying **wrong words**, and everything here is built and evaluated against both.

It has two jobs of equal weight: (1) be genuinely useful and free, and (2) be credible evidence of hands-on AI and fintech product leadership. Anything generic, padded or untested fails both.

## Read first, every session

1. `STATUS.md`: what exists, what's tested, and what's only planned.
2. `ROADMAP.md`: what's next and in what order.
3. `docs/standards.md`: the rules that every change follows.
4. `docs/strategy.md` and `docs/adr/`: only when changing positioning, scope or structure.

## Repo map

| Path | Contents |
|---|---|
| `datasets/quillfinch/` | The synthetic fintech company: generator, data card and tests (R1) |
| `mcp/` | Read-only MCP servers: `fintech-data/` (R2), and rule lookup later |
| `jurisdictions/` | Rule packs. Every excerpt records its source URL, retrieval date and reuse terms. |
| `skills/` | Portable `SKILL.md` folders |
| `agents/` | Python agents, each with its own `evals/` |
| `evals/` | Harness and shared checks (grounding, citation) |
| `playbook/` | Leadership and operating templates with filled fictional examples |
| `masterclasses/` | Guided builds with verifiable checkpoints |
| `templates/` | The README template every resource uses |
| `docs/` | Strategy, standards and ADRs |

Everything lives in this one repo until a part has outside users who want it separately ([ADR 0001](docs/adr/0001-single-hub-repo.md)).

## Design rules (no duplicated functionality)

- **A skill is the method.** It's a self-contained folder (`SKILL.md`, plus optional `scripts/`, `references/` and `examples/`) that works when copied on its own into Claude, Claude Code or Codex.
- **An agent is a skill, plus MCP tools, plus an eval suite.** The agent loads its skill's `SKILL.md` as its instructions. Never copy method text into an agent.
- **Numbers come from tools, not tokens.** Any figure an agent states must come from a tool result in the same run. Arithmetic and statistics belong in a script, never in a prompt.
- **Rules come from rule packs, not memory.** Any rule an agent cites must exist in a `jurisdictions/` pack and be quoted exactly.
- **Humans own consequential decisions.** Agents draft and advise, and they're read-only by default. Compliance agents never output "compliant"; they end with a decision for a person.
- **One implementation per calculation.** If a skill ships a calculation script (e.g. `unit_economics.py`), the MCP server imports it rather than re-implementing it.
- **One dataset for numeric work.** Numeric agents, evals and masterclasses use `datasets/quillfinch`. Its injected patterns (in `DATA_CARD.md` and `ground_truth.json`) are the ground truth.

## Commands

Add each command here in the same commit as the code it runs.

- `python -m pip install --group dev`: dev tools (pytest, ruff) plus `mcp`; needs pip 25.1+. `--group mcp` installs only the server's dependency.
- `python datasets/quillfinch/generate.py --seed 42`: build the dataset into `datasets/quillfinch/out/` (gitignored)
- `pytest`: all tests, offline, no API key (about 30 s)
- `ruff check . && ruff format --check .`: lint and format, as CI runs them
- `python mcp/fintech-data/server.py`: the R2 data server on stdio (needs the dataset generated first)
- `python evals/harness.py --cases C.jsonl --runs R.jsonl --min grounding=1.0`: score recorded runs (R12)
- `python playbook/weekly_review.py --week 44`: weekly business review tables (R14; needs the dataset generated first)
- `python skills/unit-economics-review/scripts/unit_economics.py --help`: unit economics from figures or a CSV (R4)
- `python skills/experiment-readout/scripts/readout.py --help`: A/B test readout from counts or a CSV (R6)
- `python skills/fintech-ai-launch-review/scripts/autonomy_policy.py check <file>`: checks what an AI feature may do alone (R7)
- `python skills/ai-eval-plan/scripts/eval_plan.py --risk wrong_fee=99% cases.jsonl`: how many cases a pass mark needs, and whether the cases work (R8)
- `python -m pip install --group agent`: runtime deps for live agent runs (mcp, anthropic)
- `python agents/growth-analyst/growth_analyst.py ask "..."` / `... eval`: R9 live question / live eval run (needs Claude API credentials; billed)
- `python agents/commercial-analyst/commercial_analyst.py ask "..."` / `... eval`: the same for R10

Tests live next to the code they test (`<folder>/**/test_*.py`). Give each test file a unique name.

**The dataset's public API is its output files and DATA_CARD.md**, not `generate.py`'s functions. Other folders read the CSVs and `ground_truth.json`. If a pattern constant changes, update DATA_CARD's measured figures and the pinned checksum in the same commit.

## Skill locations (verified 20 Dec 2026)

| Client | Repo-level | User-level |
|---|---|---|
| Claude Code | `.claude/skills/<name>/SKILL.md` | `~/.claude/skills/` |
| Codex | `.agents/skills/` (scanned from the cwd up to the repo root) | `~/.agents/skills/` |

The Claude Code plugin is `.claude-plugin/marketplace.json`, with `skills/` as the plugin folder. **Add every new skill to its `skills` list** (a test checks this), and run `claude plugin validate .` after editing it.

Recheck these against the client docs before writing an install script.

## Definition of done (every resource)

1. Its README follows `templates/resource-README.md`: what and why, who it's for, install, quickstart, worked example, architecture, limitations and evaluation criteria.
2. It runs from a fresh clone by following its README and nothing else.
3. It uses synthetic data only, clearly labelled.
4. Its tests or eval suite pass in CI with no API key (agents use recorded replay fixtures).
5. Its row in `STATUS.md` is updated with the **real** result, date and model, in the same commit. For agents, that includes cost per task and latency.
6. It meets its acceptance criteria in `docs/strategy.md` §6, which were written before it was built.
7. An agent starts with a problem statement and an ROI case in its README.

## Integrity rules (non-negotiable)

- Never fabricate adoption figures, stars, users, test results, eval scores, testimonials, achievements or contributions.
- Never present something planned as available. If it isn't built and tested, it's marked *Planned*.
- Never put David's career facts in public files unless he has supplied and confirmed them.
- Never use confidential employer, client or customer information. That includes "anonymised" versions.
- Never add a rule excerpt without its source URL, retrieval date and reuse terms.
- Never push, publish, tag or open a release without David's explicit approval.

## Security rules

- No secrets in the repo. Keys come from the environment, `.env` is gitignored, and CI runs gitleaks.
- MCP tools are read-only, validate their inputs and return bounded results.
- Agents advise; people act. No agent moves money, sends messages or writes outside its output folder.
- New dependencies need a written reason in the PR. The default is the stdlib.

## Style

British English, plain language, no hype, and no emoji in docs. Write prompts that can be pasted as they are. Prefer fewer, deeper resources over many thin ones. Every resource carries the disclaimer: educational, not legal, compliance, financial or investment advice.
