# Status

**Last updated:** 20 Dec 2026 · **Repository:** private · **Phase:** pre-release (v0.0), v0.1 week 1

Statuses: *Planned* → *In design* → *In progress* → *Tested* (meets the definition of done) → *Released* (in a tagged version). Results are copied from real runs only.

| ID | Resource | Folder | Status | Last verified result | Known limitations |
|---|---|---|---|---|---|
| R1 | Quillfinch synthetic fintech dataset | `datasets/quillfinch` | Tested (local) | 20 Dec 2026, macOS, Python 3.14.7: 14/14 tests pass on seed 42; pattern tests also pass on seeds 1, 7, 2026, 31337 and 99; generation 2.8 s; fresh-copy run passed. CI run #3 (20 Dec 2026, commit 4f82729): all tests pass, pinned checksum included, on ubuntu and macOS with Python 3.11 and 3.14. | No seasonality, FX rate history or refunds; illustrative rates (see DATA_CARD) |
| R2 | Read-only data MCP server | `mcp/fintech-data` | Planned | — | — |
| R3 | zero-to-one-bet-memo | `skills/` | Planned | — | — |
| R4 | unit-economics-review | `skills/` | Planned | — | — |
| R5 | growth-diagnosis | `skills/` | Planned | — | — |
| R6 | experiment-readout | `skills/` | Planned | — | — |
| R7 | fintech-ai-launch-review | `skills/` | Planned | — | — |
| R8 | ai-eval-plan | `skills/` | Planned | — | — |
| R9 | growth-analyst | `agents/growth-analyst` | Planned | — | — |
| R10 | commercial-analyst | `agents/commercial-analyst` | Planned | — | — |
| R11 | finprom-reviewer | `agents/finprom-reviewer` | In design | — | No rule pack yet: source and reuse-terms review pending |
| R12 | Eval harness | `evals/` | Planned | — | — |
| R13 | Grounding check | `evals/` | Planned | — | — |
| R14 | Decision and operating cadence kit | `playbook/` | Planned | — | — |
| R15 | Masterclass 01: grounded fintech agent | `masterclasses/` | Planned | — | — |
| — | advice-boundary-guard | `agents/advice-boundary-guard` | Planned (after the 15) | — | — |

## Repository-level

| Item | State |
|---|---|
| Strategy | Approved 20 Dec 2026; merged plan in `docs/strategy.md`, decision in ADR 0002 |
| Licence | Apache-2.0 (code), CC BY 4.0 (docs and datasets) |
| CI | `secret-scan` (gitleaks) and `test` (ruff and pytest; macOS and Linux; Python 3.11 and 3.14). Green since run #3. The secret-scan job warns that `actions/checkout@v4` and `gitleaks-action@v2` target the deprecated Node.js 20. |
| Jurisdiction packs (UK FCA, EU ESMA, UAE DFSA, UAE VARA) | Folders only. No excerpts until source and reuse terms are reviewed. |

## Open decisions (David)

- Verified facts for the profile README (title, years, domains, links).
- Whether a private project may be named as a public case study.
