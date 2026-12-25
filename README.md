# Trustworthy Fintech AI

**Evaluated, human-in-the-loop AI agents, eval packs, skills and playbooks for regulated retail fintech**: payment and FX apps, brokers, wealth apps and financial super apps.

> **Fintech AI fails in two ways: it states numbers that aren't true, or it says things a regulator doesn't allow.** Everything here is built, and evaluated, against both.

> Pre-release (v0.0). Working today: the [Quillfinch synthetic fintech dataset](datasets/quillfinch). Built and tested, not yet released: the [data MCP server](mcp/fintech-data), the [grounding check and eval harness](evals), the [growth-analyst agent](agents/growth-analyst) (live smoke eval passed), two [skills](skills) and [Masterclass 01](masterclasses/01-grounded-fintech-agent). Everything else is planned or in design; see [STATUS.md](STATUS.md) for what's tested and how. First release target: **v0.1 "Grounded Fintech Agent"**.

---

## Start here

| You want to… | Start with | Status |
|---|---|---|
| Practise growth, commercial or experiment analysis on realistic fintech data with known answers | [Quillfinch dataset](datasets/quillfinch) | **Available** |
| Connect Claude Code to that data (Codex steps included, unverified) | [`mcp/fintech-data`](mcp/fintech-data) | Tested, including in Claude Code |
| Give it a CSV and find out why a conversion rate moved, with every number traceable | [`growth-diagnosis`](skills/growth-diagnosis) skill → [`growth-analyst`](agents/growth-analyst) agent | Built; live smoke eval passes (run 2), see STATUS |
| Check that your agent isn't making numbers up | [Grounding check](evals) | Tested locally |
| Turn a new product idea into a bet you can lose cheaply, with a calculated stop number | [`zero-to-one-bet-memo`](skills/zero-to-one-bet-memo) skill | Tested in Claude Code; memos can run slightly over the length limit |
| Build a grounded agent yourself, step by step | [Masterclass 01](masterclasses/01-grounded-fintech-agent) | Built; tester run pending |
| Review marketing copy against financial-promotion rules | [`finprom-reviewer`](agents/finprom-reviewer) | In design (v0.2) |

## Try it now

```bash
git clone https://github.com/davidsarikas/trustworthy-fintech-ai.git
cd trustworthy-fintech-ai
python datasets/quillfinch/generate.py --seed 42    # stdlib only, about 3 s
```

Or add the two [skills](skills) to Claude Code, by typing this in it:

```
/plugin marketplace add davidsarikas/trustworthy-fintech-ai
/plugin install fintech-product-skills@trustworthy-fintech-ai
```

The dataset gives you a year of data from **Quillfinch**, a fictional UK/EU payments and FX app, with seven problems planted in it: a segment-level KYC collapse, a mix shift that looks like worse onboarding, a loss-making partner, a pricing leak, a fraud spike, a genuine A/B winner and a fake one. The answers are in its [data card](datasets/quillfinch/DATA_CARD.md), so you can check whether an analyst, human or AI, finds them.

## How it fits together

```mermaid
flowchart LR
  subgraph LAB[Fintech Product Lab]
    D[(datasets/<br/>synthetic company)] --> M[mcp/<br/>read-only servers]
    J[jurisdictions/<br/>rule packs] --> M
  end
  S[skills/<br/>the method] --> A[agents/<br/>skill + tools]
  M --> A
  A --> E[evals/<br/>grounding + citation checks]
  E -->|evidence| P[playbook/<br/>decisions]
```

- **A skill is the method:** portable `SKILL.md` folders for Claude and Claude Code (Codex install documented, not yet verified).
- **An agent is a skill, plus read-only tools, plus an eval suite.** Agents draft and advise; people decide.
- **Two signature checks.** The *grounding check* verifies that every number matches a tool result. The *citation check* verifies that every cited rule exists in a rule pack, quoted exactly.

## What's inside

| Folder | Contents | Status |
|---|---|---|
| [`datasets/quillfinch`](datasets/quillfinch) | Synthetic fintech company with documented, tested ground truth | Available |
| [`mcp`](mcp) | Read-only MCP servers: fintech data first, rule lookup later | fintech-data tested locally |
| [`skills`](skills) | Agent Skills: 0-to-1 bet memo, growth diagnosis, unit economics, experiment readout, fintech AI launch review, eval planning | growth-diagnosis and 0-to-1 bet memo built; the rest planned |
| [`agents/finprom-reviewer`](agents/finprom-reviewer) | Reviews marketing copy against financial-promotion rules (UK FCA first), cites the rule, suggests a fix, and always requires a human decision | In design |
| [`agents`](agents) | growth-analyst, commercial-analyst, and later advice-boundary-guard | growth-analyst built and evaluated; the rest planned |
| [`evals`](evals) | A minimal harness, the grounding check and the citation check, with published results | Harness and grounding check tested locally |
| [`playbook`](playbook) | Original fintech product frameworks: strategy on a page, decision records, operating cadence | Planned |
| [`masterclasses`](masterclasses) | Hands-on lessons that each end in a working artefact | Masterclass 01 built |
| [`jurisdictions`](jurisdictions) | Rule packs (UK FCA, EU ESMA, UAE DFSA, UAE VARA). Fork the repo and add yours. | Planned |

Plan: [ROADMAP.md](ROADMAP.md) · strategy: [docs/strategy.md](docs/strategy.md) · decisions: [docs/adr](docs/adr)

## Principles

1. **Pick the problem before the model.** Every agent starts with a problem statement and an ROI case.
2. **Numbers come from tools, not tokens.** Agents read figures from deterministic tools and cite them.
3. **Evals before launch.** Thresholds are fixed before testing, and each release publishes pass rates, cost per task, latency and known failure modes.
4. **Humans own consequential decisions.** Agents draft and are read-only by default; people approve.
5. **Synthetic data only, clearly labelled.** No customer or employer data.

## Important

This project is educational and does **not** provide legal, compliance, financial or investment advice. A tool finding no issues does not mean content is compliant.

## Contributing and licence

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Code is under [Apache-2.0](LICENSE); documentation and datasets are under [CC BY 4.0](LICENSE-docs) unless stated otherwise.

Built by [David Sarikas](https://github.com/davidsarikas).
