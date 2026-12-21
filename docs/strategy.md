# Strategy

**Status:** approved 20 Dec 2026 · merged from the AI-Native Product plan (see [ADR 0002](adr/0002-merge-ai-native-product-plan.md))

## 1. What this is

**Trustworthy Fintech AI** is an open-source hub of evaluated, human-in-the-loop AI agents, evals, skills and playbooks for regulated retail fintech: payment and FX apps, brokers, wealth apps and financial super apps. It's built by David Sarikas.

It has two jobs of equal weight:
1. Be genuinely useful and free for product managers and AI builders.
2. Be credible, inspectable evidence of hands-on AI and fintech product leadership.

## 2. Positioning

> **Fintech AI fails in two ways: it states numbers that aren't true, or it says things a regulator doesn't allow.** Everything here is built, and evaluated, against both.

| Failure | What this repo provides | Signature check |
|---|---|---|
| **Wrong numbers.** A margin, conversion rate or balance the model made up. | Agents that read every figure from deterministic tools and cite it | **Grounding check:** every number in an answer must match a tool result from the same run |
| **Wrong words.** A promotion that misleads, or a chatbot that drifts into advice. | Reviewers that cite the rule they rely on and leave the decision to a person | **Citation check:** every rule cited must exist in the rule pack, quoted exactly |

The themes behind it are AI and agentic systems, fintech, product leadership, commercial intelligence, product growth and 0-to-1 product development.

## 3. Landscape (checked 20 Dec 2026)

| Reference | What we adopt | Where we differ |
|---|---|---|
| Marily Nika's [ai-product-academy-toolkit](https://github.com/marilynika/ai-product-academy-toolkit) (281★) | A "choose your starting point" table, a no-code path, fictional examples, and an educational disclaimer | We go deep on one domain and make agents work on data |
| Dean Peters' [Product-Manager-Skills](https://github.com/deanpeters/Product-Manager-Skills) (8.4k★) | Starting by situation, one-click installs for each client, and release ZIPs | We don't compete on volume of generic frameworks |
| Fintech + AI PM repos on GitHub | — | The ones we found were thin and untested. There's no runnable, evaluated toolkit for regulated money products. |

## 4. Architecture

```mermaid
flowchart LR
  subgraph LAB[Fintech Product Lab]
    D[(datasets/<br/>Quillfinch)] --> M[mcp/<br/>read-only servers]
    J[jurisdictions/<br/>rule packs] --> M
  end
  S[skills/<br/>the method] --> A[agents/<br/>skill + tools]
  M --> A
  A --> E[evals/<br/>grounding + citation]
  E -->|evidence| P[playbook/<br/>decisions]
  C[masterclasses/] -.teach.-> A
```

- **A skill is the method:** portable `SKILL.md` folders for Claude and Claude Code, written to the open Agent Skills format so they also install in Codex (not yet verified there).
- **An agent is a skill, plus MCP tools, plus an eval suite.** The agent loads its skill as its instructions, so the method lives in one place.
- **Shared ground truth.** Numeric agents run on the Quillfinch dataset, whose planted patterns are known. Compliance agents run on rule packs whose sources are recorded.
- **One hub repo** ([ADR 0001](adr/0001-single-hub-repo.md)). A part moves to its own repo only when it has outside users who want it separately.

| Long-term module (from the original ecosystem plan) | Lives in |
|---|---|
| Fintech Product Lab | `datasets/`, `mcp/`, `jurisdictions/` |
| Product Manager Skills | `skills/` |
| Product Manager Agents | `agents/` |
| AI Product Evals | `evals/` |
| Product Leadership OS | `playbook/` |
| Product AI Masterclasses | `masterclasses/` |

## 5. Repository layout

```
trustworthy-fintech-ai/
├── README.md  AGENTS.md  CLAUDE.md  ROADMAP.md  STATUS.md
├── CONTRIBUTING.md  SECURITY.md  LICENSE (Apache-2.0)  LICENSE-docs (CC BY 4.0)
├── pyproject.toml            # dev tools now; runtime deps arrive with the code that needs them
├── datasets/quillfinch/      # generate.py  DATA_CARD.md  test_dataset.py
├── mcp/fintech-data/         # read-only data server (R2)
├── jurisdictions/<pack>/     # rule excerpts with source, date and reuse terms
├── skills/<skill>/           # SKILL.md  [scripts/ references/ examples/]
├── agents/<agent>/           # agent.py  README.md  evals/
├── evals/                    # harness and checks
├── playbook/                 # templates with filled fictional examples
├── masterclasses/
├── templates/resource-README.md
└── docs/  strategy.md  standards.md  adr/
```

## 6. The initial 15 resources

**Definition of done for every resource:** see [AGENTS.md](../AGENTS.md#definition-of-done-every-resource).

| # | Resource | Folder | Acceptance criteria (in addition to the definition of done) |
|---|---|---|---|
| R1 | **Synthetic fintech dataset (Quillfinch)**: customers, accounts, transactions, onboarding funnel, disputes, partners, experiments | `datasets/quillfinch` | Stdlib only. Same seed gives a byte-identical output (hash test). No real personal data. DATA_CARD lists every injected pattern as ground truth for evals. Generates in under 10 s. |
| R2 | **Read-only fintech data MCP server**: metrics, segment queries, funnel, cohort, unit economics | `mcp/fintech-data` | Every tool is read-only, with validated inputs and bounded results. Unit test per tool. Install documented for Claude Code and Codex, and verified in both. (Codex verification moved to v0.2 on 21 Dec 2026; Codex install stays documented, marked unverified.) |
| R3 | **Skill: zero-to-one-bet-memo**: riskiest assumption, cheapest falsifying test, kill criteria, pre-mortem | `skills/` | A one-page memo with named kill criteria and a test date. A worked fictional example. Tested on 3 prompts in Claude Code and Codex, with outputs saved. (Codex verification moved to v0.2 on 21 Dec 2026; Codex install stays documented, marked unverified.) |
| R4 | **Skill: unit-economics-review**: CAC, LTV, contribution margin, payback, fintech revenue lines | `skills/` | Ships `scripts/unit_economics.py` (stdlib, with a self-check) so the arithmetic isn't done by the LLM. Flags the assumptions that drive most of the outcome. Example on R1 data. |
| R5 | **Skill: growth-diagnosis**: driver tree, then segment and time decomposition, then ranked hypotheses | `skills/` | Works without data (the method alone) and with R2. Every hypothesis has a stated check. Distinguishes a mix shift from a rate change. |
| R6 | **Skill: experiment-readout**: a decision-ready A/B readout with guardrails and sample-ratio checks | `skills/` | Statistics come from a script, not the LLM. Refuses to call a winner on an underpowered or sample-ratio-mismatched test (R1 pattern P7). |
| R7 | **Skill: fintech-ai-launch-review**: go/no-go for AI features in regulated products, including an agent autonomy policy | `skills/` | Outputs a review and a machine-readable `autonomy-policy.yaml`. Covers money movement, explainability, vulnerable customers and human oversight. Not legal advice, stated clearly. |
| R8 | **Skill: ai-eval-plan**: feature spec to eval plan (failure modes, dataset spec, rubric, thresholds set before testing) | `skills/` | Output loads directly into R12's case format. |
| R9 | **Agent: growth-analyst**: "why did metric X move?" using R5 and R2 | `agents/growth-analyst` | Finds R1's growth patterns at or above the threshold set in its eval suite. 100% of the numbers it quotes pass R13. Offline replay mode needs no API key. |
| R10 | **Agent: commercial-analyst**: margin-negative segments, partners and pricing leaks using R4 and R2 | `agents/commercial-analyst` | Finds R1 patterns P3, P4 and P5. Same grounding bar as R9. Recommendations are ranked by impact quantified from tool output. |
| R11 | **Agent: finprom-reviewer**: reviews marketing copy against financial-promotion rules, cites the rule, suggests a fix, and always ends in a human decision | `agents/finprom-reviewer` | UK FCA pack first: every excerpt records its source URL, retrieval date and reuse terms, checked before inclusion. 100% of cited rules pass the citation check. Labelled synthetic eval set with recall and precision thresholds fixed beforehand, and missed cases published. Never outputs "compliant". Reports cost per task and latency. |
| R12 | **Eval harness (minimal)**: JSONL cases, deterministic checks first, optional LLM judge, markdown report | `evals/` | Runs under pytest in CI with no API key (replay mode). Reports pass rate per check, cost per task and latency. |
| R13 | **Grounding check**: every number in an answer must match a value from that run's tool results | `evals/` | Catches seeded fabrications in its own fixtures, with precision and recall reported. Handles %, currency, rounding and separators. |
| R14 | **Playbook: decision and operating cadence kit**: strategy on a page, decision record, weekly business review, quarterly bet review | `playbook/` | Each template has a filled fictional example. The weekly business review pulls its numbers from R2. No content reflects any employer. |
| R15 | **Masterclass 01: build a grounded fintech agent in 90 minutes** | `masterclasses/01-grounded-fintech-agent` | A tester new to the repo completes it from a fresh clone, and every checkpoint has a verifiable expected output. |

**Next after the 15:** `advice-boundary-guard` (does a fintech chatbot drift into personalised advice or drop risk warnings?), MCP rule lookup, and EU/ESMA and UAE DFSA/VARA rule packs, which are welcome as contributions.

**Cut from the original plan:** the experiment-readout *agent*. The R6 skill and its stats script already cover the job, and an agent wrapper would duplicate them.

## 7. First public release: v0.1.0 "Grounded Fintech Agent"

**Contents:** R1, R2, R3, R5, R9, R12, R13 and R15.

**Why first:** it's an end-to-end story that runs in minutes, R1 is already built, and it proves the "wrong numbers" half of the positioning with evidence.

**v0.2.0** then proves the "wrong words" half with the finprom-reviewer (R11), alongside the commercial-analyst (R10). The plan and release gate are in [ROADMAP.md](../ROADMAP.md).
