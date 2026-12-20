# 0002 Merge the AI-Native Product plan into this repo

Status: Accepted · 2026-12-20

**Context.** A second flagship plan, "AI-Native Product" (grounded agents on a synthetic fintech dataset, with evals that check numbers), was drafted in parallel with this hub. Keeping both repos would have duplicated skills, evals, masterclasses and MCP servers.

**Decision.** This repo is the single flagship. The other plan's work moves in under this repo's existing folders, licence and principles:
- the dataset goes to `datasets/quillfinch/`, the data MCP server to `mcp/fintech-data/`, and the Leadership OS to `playbook/`;
- the positioning becomes "wrong numbers and wrong words", with the grounding check and the citation check as the two signature evals;
- the finprom-reviewer becomes R11 and replaces the experiment-readout agent, which duplicated the R6 skill;
- the licence stays Apache-2.0 for code and CC BY 4.0 for docs and datasets.

**Consequences.** v0.1 ships the numeric half (dataset, data server, growth agent, grounding check), because its foundation is already built and tested. The finprom-reviewer moves to v0.2, and this README's earlier "first release target" changes accordingly.
