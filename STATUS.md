# Status

**Last updated:** 20 Dec 2026 · **Repository:** private · **Phase:** pre-release (v0.0), v0.1 week 3

Statuses: *Planned* → *In design* → *In progress* → *Tested* (meets the definition of done) → *Released* (in a tagged version). Results are copied from real runs only.

| ID | Resource | Folder | Status | Last verified result | Known limitations |
|---|---|---|---|---|---|
| R1 | Quillfinch synthetic fintech dataset | `datasets/quillfinch` | Tested (local) | 20 Dec 2026, macOS, Python 3.14.7: 14/14 tests pass on seed 42; pattern tests also pass on seeds 1, 7, 2026, 31337 and 99; generation 2.8 s; fresh-copy run passed. CI run #3 (20 Dec 2026, commit 4f82729): all tests pass, pinned checksum included, on ubuntu and macOS with Python 3.11 and 3.14. | No seasonality, FX rate history or refunds; illustrative rates (see DATA_CARD) |
| R2 | Read-only data MCP server | `mcp/fintech-data` | In progress | 20 Dec 2026, macOS, Python 3.14.7, mcp 2.4.0: 22/22 tests pass (per-tool values match DATA_CARD, 11 bad-input cases rejected, in-memory and stdio MCP calls). Week 3 (20 Dec 2026, local): `decompose_change` added; 26/26 tests pass. CI run #5 (20 Dec 2026, commit 1370a0d): all 4 test jobs pass on ubuntu and macOS with Python 3.11 and 3.14 (ubuntu 3.11: 61 passed in 20.3 s). Fresh-copy install and stdio call passed. **Not yet verified in a client:** Claude Code registered the server (`claude mcp add -s project`) but holds it as "Pending approval", and a model call failed because the CLI's sign-in had expired. Codex CLI not installed on this machine, so the config is documented from Codex source but unverified. | No cohort retention or experiment tool yet; unit economics limited to acquisition cost and contribution |
| R3 | zero-to-one-bet-memo | `skills/zero-to-one-bet-memo` | In progress | 21 Dec 2026: SKILL.md, worked fictional example (memo 471 words, kill criteria with a calendar test date) and 3 test prompts with pass conditions written. **Not yet tested in a client:** Claude Code is signed out on this machine. Codex testing moved to v0.2. | Checks are read by a person, not scored |
| R4 | unit-economics-review | `skills/` | Planned | — | — |
| R5 | growth-diagnosis | `skills/growth-diagnosis` | In progress | 20 Dec 2026: `mix_rate.py` 4/4 tests pass; via R2's `decompose_change`, P2 shows as a mix shift (mix -0.0611 of a -0.0624 change) and P1 as a DE small_business rate effect (-0.1344). **Not yet tested in a client:** needs Claude Code signed in, to install it in a scratch project and ask a question. | Rates only; one metric at a time |
| R6 | experiment-readout | `skills/` | Planned | — | — |
| R7 | fintech-ai-launch-review | `skills/` | Planned | — | — |
| R8 | ai-eval-plan | `skills/` | Planned | — | — |
| R9 | growth-analyst | `agents/growth-analyst` | Tested (live smoke eval, 3 cases) | All live runs 20 Dec 2026, claude-opus-5-5, effort high, thresholds set before run 1. **Run 1:** patterns 5/5, no-advice 3/3, **grounding 2/3 (failed)**: the one flagged number, "14", was in a suggested check ("at 7 and 14 days old"), not a data claim; $0.1340 mean cost per task, 35.2 s median latency. Kept in `evals/runs-1.jsonl` and `runs-1.md`. **Fix:** the agent rule on numbers now covers suggested checks and next steps; the grounding checker was left unchanged. **Run 2:** patterns 5/5, no-advice 3/3, **grounding 3/3**; $0.1293 mean cost per task ($0.3878 total), 33.8 s median latency (28.3–43.1 s), 4–6 turns. Answers read in full: all three find the planted pattern and name a human check. Approximate figures ("about 0.47") trace to tool values (0.469). Runs and report: `evals/runs.jsonl`, `runs.md`. Offline: 6/6 tests pass, including replay of run 2 with no API key. | 3 cases is a smoke test, and one rule change followed by one re-run on the same 3 cases risks fitting to them; regex pattern checks; no LLM judge; the grounding check accepts rounded figures, so it can't catch a small rounding slip |
| R10 | commercial-analyst | `agents/commercial-analyst` | Planned | — | — |
| R11 | finprom-reviewer | `agents/finprom-reviewer` | In design | — | No rule pack yet: source and reuse-terms review pending |
| R12 | Eval harness | `evals/` | Tested (local) | 20 Dec 2026, macOS, Python 3.14.7: 11/11 tests pass. Example run (3 hand-written runs, not model output): grounding 2/3, exit code 1 on the planted figure, as designed. CI run #5 (20 Dec 2026, commit 1370a0d): all 4 test jobs pass on ubuntu and macOS with Python 3.11 and 3.14 (ubuntu 3.11: 61 passed in 20.3 s). | No LLM judge; cost and latency are reported only when runs record them |
| R13 | Grounding check | `evals/` | Tested (local) | 20 Dec 2026, macOS, Python 3.14.7: 14/14 tests pass. On 12 hand-labelled fixtures (6 seeded fabrications): precision 1.0, recall 1.0. Including the 13th, a known-limitation fixture: precision 1.0, recall 6/7. CI run #5 (20 Dec 2026, commit 1370a0d): all 4 test jobs pass on ubuntu and macOS with Python 3.11 and 3.14 (ubuntu 3.11: 61 passed in 20.3 s). | Misses a wrong number that coincides with another tool value; sign-insensitive; bare integers up to 10 are exempt |
| R14 | Decision and operating cadence kit | `playbook/` | Planned | — | — |
| R15 | Masterclass 01: grounded fintech agent | `masterclasses/01-grounded-fintech-agent` | In progress | 21 Dec 2026, local: every checkpoint command run and its output pasted as the expected output; `pytest masterclasses` 2/2 pass (checkpoints 3 and 4). **Not yet done by a tester new to the repo**, and the 90-minute time is untimed. | Checkpoints 2, 6, 9 are self-judged; 8 is billed and has no fixed output |
| — | advice-boundary-guard | `agents/advice-boundary-guard` | Planned (after the 15) | — | — |

## Repository-level

| Item | State |
|---|---|
| Strategy | Approved 20 Dec 2026; merged plan in `docs/strategy.md`, decision in ADR 0002 |
| Licence | Apache-2.0 (code), CC BY 4.0 (docs and datasets) |
| CI | `secret-scan` (gitleaks) and `test` (ruff and pytest; macOS and Linux; Python 3.11 and 3.14). Green since run #3. Secret-scan on `actions/checkout@v7` and `gitleaks-action@v3` (Node.js 24) since run #5: "No leaks detected", no Node.js 20 warning. Run #7 (`0baa427`, week 3) and run #8 (`ebbd6ab`, week 4) completed successfully; job logs not opened, so test counts in CI aren't recorded here. |
| Fresh-copy check | 21 Dec 2026, macOS, Python 3.14.7: the files a commit would contain, copied to an empty folder; new venv; Masterclass 01 checkpoints 0–7 printed their expected output; full suite 77 passed; ruff clean. Then a real clone from GitHub, 21 Dec 2026, commit `ebbd6ab`, same machine: checkpoints 0–7 matched their expected output (exit codes 1 at checkpoint 5, 0 at checkpoint 7); full suite 77 passed. Run by the author, not by a tester new to the repo. |
| v0.1.0 release gate | Not met. Codex moved to v0.2 (decision 21 Dec 2026). Open: MCP server verified in Claude Code; R3 tested in Claude Code; Masterclass 01 done by a tester new to the repo; David's review of every public file. |
| Branch protection | Ruleset `protect-main` (21 Dec 2026): default branch, restrict deletions, block force pushes, no bypass list. Active, but GitHub doesn't enforce rulesets on a private repo on a free personal account; it takes effect when the repo goes public. |
| Jurisdiction packs (UK FCA, EU ESMA, UAE DFSA, UAE VARA) | Folders only. No excerpts until source and reuse terms are reviewed. |

## Open decisions (David)

- Verified facts for the profile README (title, years, domains, links).
- Whether a private project may be named as a public case study.
