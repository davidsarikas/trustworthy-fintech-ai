# Trustworthy Fintech AI

**Free, open-source tools for product managers and developers who use AI on financial products and need its answers to be right.** Use them at work, learn from them, or build on them.

> **Fintech AI fails in two ways: it states numbers that aren't true, or it says things a regulator doesn't allow.** This project tackles both, starting with the numbers.

> Pre-release (v0.0). The tools for wrong numbers are built and tested. The tools for wrong words are planned for v0.2. [STATUS.md](STATUS.md) shows what was tested, how, and what failed.

## Pick your route

### <img src="docs/icons/product.svg" width="26" alt=""> Product managers: use it on your own work
No coding needed, but you do need [Claude Code](https://code.claude.com/docs) and Python 3.11+. Type these two commands in Claude Code:

```
/plugin marketplace add davidsarikas/trustworthy-fintech-ai
/plugin install fintech-product-skills@trustworthy-fintech-ai
```

Then ask in plain words:

| Your question | What you get |
|---|---|
| "Why did activation drop? The data is in signups.csv." | When it moved, which customers are behind it, and whether conversion got worse or you're just getting different customers. [See a real answer](skills/growth-diagnosis/tests/claude-code-csv-activation.md). |
| "We want to build X for Y. Write the bet memo." | One page with the riskiest assumption, the cheapest test, and the result at which you should stop. [See a real answer](skills/zero-to-one-bet-memo/tests/claude-code-stop-number.md). |

Remove names, emails and account numbers from your data first, and check your company allows you to use it with AI tools.

### <img src="docs/icons/developer.svg" width="26" alt=""> Developers: build AI that doesn't make numbers up

```bash
git clone https://github.com/davidsarikas/trustworthy-fintech-ai.git
cd trustworthy-fintech-ai
python3 datasets/quillfinch/generate.py --seed 42    # Python 3.11+, nothing to install
```

| You want to | Start with |
|---|---|
| Catch numbers your agent made up, in your own tests, with no API key | [Grounding check and eval harness](evals) |
| Test an agent on realistic fintech data with known answers | [Quillfinch dataset](datasets/quillfinch) |
| Give an agent safe, read-only access to that data | [Data MCP server](mcp/fintech-data) |
| Read a small working agent with its test results | [growth-analyst](agents/growth-analyst) or [commercial-analyst](agents/commercial-analyst) |

### <img src="docs/icons/learn.svg" width="26" alt=""> Anyone who wants to learn: build it step by step
[Masterclass 01](masterclasses/01-grounded-fintech-agent) goes from an empty folder to a checked AI analyst in about 90 minutes, with the expected result shown at most steps.

You can also test yourself on **Quillfinch**, a made-up payments app with a year of data and seven planted patterns, including a collapse in identity checks, a loss-making partner and an A/B test win that isn't real. Try to find them before you open the [answers](datasets/quillfinch/DATA_CARD.md).

## <img src="docs/icons/connect.svg" width="26" alt=""> How it fits together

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
- **Two signature checks.** The *grounding check* verifies that every number matches a tool result. The *citation check* verifies that every cited rule exists in a rule pack, quoted exactly. It has been tested on hand-written answers, but not yet on an AI agent's.

## <img src="docs/icons/folder.svg" width="26" alt=""> What's inside

| Folder | Contents | Status |
|---|---|---|
| [`datasets/quillfinch`](datasets/quillfinch) | Synthetic fintech company with documented, tested ground truth | Available |
| [`mcp`](mcp) | Read-only MCP servers: fintech data first, rule lookup later | fintech-data tested locally |
| [`skills`](skills) | Agent Skills: 0-to-1 bet memo, growth diagnosis, unit economics, experiment readout, fintech AI launch review, eval planning | growth-diagnosis, 0-to-1 bet memo, unit economics, experiment readout and fintech AI launch review built; eval planning planned |
| [`agents/finprom-reviewer`](agents/finprom-reviewer) | Reviews marketing copy against financial-promotion rules (UK FCA first), cites the rule, suggests a fix, and always requires a human decision | In design |
| [`agents`](agents) | growth-analyst, commercial-analyst, and later advice-boundary-guard | growth-analyst and commercial-analyst built and evaluated; the rest planned |
| [`evals`](evals) | A minimal harness, the grounding check and the citation check, with published results | Tested; the citation check hasn't been used on an AI agent yet |
| [`playbook`](playbook) | Strategy on a page, decision record, weekly business review and quarterly bet review, each with a filled example that tells one connected story | Tested locally |
| [`masterclasses`](masterclasses) | Hands-on lessons that each end in a working artefact | Masterclass 01 built |
| [`jurisdictions`](jurisdictions) | Rule packs (UK FCA, EU ESMA, UAE DFSA, UAE VARA). Fork the repo and add yours. | UK pack started: legislation only, no FCA Handbook rules yet; the rest planned |

Plan: [ROADMAP.md](ROADMAP.md) · strategy: [docs/strategy.md](docs/strategy.md) · decisions: [docs/adr](docs/adr)

## <img src="docs/icons/principles.svg" width="26" alt=""> Principles

1. **Pick the problem before the model.** Every agent starts with a problem statement and an ROI case.
2. **Numbers come from tools, not tokens.** Agents read figures from deterministic tools and cite them.
3. **Evals before launch.** Thresholds are fixed before testing, and each release publishes pass rates, cost per task, latency and known failure modes.
4. **Humans own consequential decisions.** Agents draft and are read-only by default; people approve.
5. **Synthetic data only, clearly labelled.** No customer or employer data.

## Important

This project is educational and does **not** provide legal, compliance, financial or investment advice. A tool finding no issues does not mean content is compliant.

## <img src="docs/icons/community.svg" width="26" alt=""> Contributing and licence

Product managers, developers and compliance people are all welcome, and you don't need to write code to help: a confusing step or a wrong answer is a useful report. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Code is under [Apache-2.0](LICENSE); documentation and datasets are under [CC BY 4.0](LICENSE-docs) unless stated otherwise.

Built by [David Sarikas](https://github.com/davidsarikas).
