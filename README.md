# Trustworthy Fintech AI

**Evaluated, human-in-the-loop AI agents, eval packs, skills and playbooks for regulated retail fintech** – brokers, wealth apps and financial super apps.

> 🚧 Pre-release (v0.0). Nothing here is ready to use yet. First release target: the Financial Promotions Reviewer.

## What's inside
| Folder | What it will contain | Status |
|---|---|---|
| [`agents/finprom-reviewer`](agents/finprom-reviewer) | Reviews marketing copy against financial-promotion rules (UK FCA, EU/ESMA, UAE DFSA & VARA), cites the rule, suggests a fix, and always requires a human decision | in design |
| [`agents/advice-boundary-guard`](agents/advice-boundary-guard) | Checks whether a fintech chatbot drifts into personalised investment advice or drops risk warnings | planned |
| [`evals`](evals) | Eval packs and red-team scenarios for financial AI, with published results | planned |
| [`skills`](skills) | Installable Agent Skills for fintech product leaders (Claude Code, Codex) | planned |
| [`playbook`](playbook) | Original fintech product frameworks and templates | planned |
| [`masterclasses`](masterclasses) | Hands-on lessons that each end in a working artefact | planned |
| [`mcp`](mcp) | Read-only MCP server for looking up rules | planned |
| [`jurisdictions`](jurisdictions) | Rule packs – fork the repo and add yours | planned |

## Principles
- **Pick the problem before the model.** Every agent starts with a problem statement and an ROI case.
- **Evals before launch.** Each release publishes pass rates, cost per task, latency and known failure modes.
- **Humans own consequential decisions.** Agents draft; people approve.
- **Synthetic data only, clearly labelled.** No customer or employer data.

## Important
This project is educational and does **not** provide legal, compliance, financial or investment advice. A tool finding no issues does not mean content is compliant.

## Licence
Code: Apache-2.0 (see [LICENSE](LICENSE)). Documentation and datasets: CC BY 4.0 unless stated otherwise.

Built by [David Sarikas](https://github.com/davidsarikas).
