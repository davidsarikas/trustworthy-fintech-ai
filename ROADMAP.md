# Roadmap

Resource IDs (R1–R15) and their acceptance criteria are in [docs/strategy.md §6](docs/strategy.md#6-the-initial-15-resources). Live state is in [STATUS.md](STATUS.md).

## Prioritised backlog

| Priority | Item | Depends on | Release |
|---|---|---|---|
| P0 | Scaffold: pyproject, CI (gitleaks, ruff and pytest on macOS and Linux), licences | — | v0.1 (done) |
| P0 | R1 Quillfinch synthetic dataset and data card | scaffold | v0.1 (tested locally) |
| P0 | R2 read-only data MCP server | R1 | v0.1 (tested, including in Claude Code) |
| P0 | R12 eval harness | — | v0.1 (tested locally) |
| P0 | R13 grounding check | R12 | v0.1 (tested locally) |
| P0 | R5 growth-diagnosis skill | — | v0.1 (tested in Claude Code, with and without data) |
| P0 | R9 growth-analyst agent and eval suite | R2, R5, R13 | v0.1 (built; live smoke eval passes on runs 2 and 3, see STATUS) |
| P0 | R3 zero-to-one-bet-memo skill | — | v0.1 (tested in Claude Code; memos can run over 500 words, accepted as a known limitation) |
| P0 | R15 Masterclass 01 and fresh-clone test | all of the above | v0.1 (built; tester run pending) |
| P1 | UK FCA financial-promotions rule pack: source and reuse-terms review first | FCA API token, or rules copied by hand | v0.2 (legislation in; Handbook rules to do) |
| P1 | Citation check (in `evals/`) | R12 | v0.2 (built and tested on hand-written answers) |
| P1 | R11 finprom-reviewer agent and labelled synthetic eval set | UK FCA pack, citation check | v0.2 |
| P1 | R4 unit-economics-review skill | R1 | v0.2 (built and tested in Claude Code) |
| P1 | R10 commercial-analyst agent | R2, R4, R13 | v0.2 (built; live smoke eval passes on runs 2 and 3, see STATUS) |
| P2 | R6 experiment-readout skill (built early, 26 Dec 2026) | R1 | v0.3 (built and tested in Claude Code) |
| P2 | R7 fintech-ai-launch-review skill (built early, 26 Dec 2026) | — | v0.3 (built and tested in Claude Code) |
| P2 | R8 ai-eval-plan skill (built early, 29 Dec 2026) | R12 | v0.3 (built; one test prompt still misses a pass condition, see STATUS) |
| P2 | R14 playbook cadence kit (built early, 26 Dec 2026) | R2 | v0.3 |
| P2 | Release ZIPs (no-code path), Claude Code plugin marketplace, OpenAI adapter for agents | skills and agents exist | v0.3 |
| P2 | Contributor onboarding: issue templates, good-first-issues, a guide to contributing rule packs | — | v0.3 |
| Later | advice-boundary-guard, MCP rule lookup, EU/ESMA and UAE DFSA/VARA packs, Masterclasses 02+, **only** where demand shows up in issues | — | — |

## 30 days → v0.1.0 "Grounded Fintech Agent"

| Week | Deliverables | Exit check |
|---|---|---|
| 1 | Scaffold, CI, R1 dataset and data card | Same seed gives the same hash; CI green |
| 2 | R2 MCP server, R12 harness, R13 grounding check | MCP verified in Claude Code and Codex (Codex moved to v0.2); grounding fixtures report precision and recall |
| 3 | R5 skill, R9 agent, eval suite run | Real eval result, cost per task and latency recorded in STATUS.md |
| 4 | R3 skill, R15 masterclass, docs QA | Fresh-clone test passes; David approves every public file; tag v0.1.0 |

## 90 days

- **Day 60, v0.2.0, "Wrong words":** the UK FCA pack, the citation check, R11 finprom-reviewer, R4 and R10.
- **Day 90, v0.3.0, "Operate":** R6, R7, R8 and R14; release ZIPs; plugin marketplace; OpenAI adapter; contributor onboarding.

**Success signals** are measured from GitHub insights after release, never estimated in advance: fresh-clone success rate, CI health, issues and PRs opened by others, rule-pack contributions, forks and stars.

## Release gate (every public release)

- [ ] Claude Code plugin installs from GitHub with the two commands in `skills/README.md` (check straight after going public)
- [ ] CI green, including a manual run, which is the only kind that scans the full history for secrets and tests on macOS: gitleaks, ruff, and pytest on macOS and Linux with Python 3.11 and 3.14
- [ ] Fresh-clone test passed and recorded
- [ ] MCP servers verified in Claude Code. Codex: verified from v0.2; until then its install steps are marked unverified (decision 21 Dec 2026)
- [ ] Every resource in the release meets the definition of done (AGENTS.md)
- [ ] Eval results in STATUS.md come from a real run (date, model, pass rate, cost per task, latency)
- [ ] Security checklist in `docs/standards.md` done
- [ ] Every rule excerpt has its source, retrieval date and reuse terms
- [ ] David has reviewed and approved every public file before the repo or release goes public
