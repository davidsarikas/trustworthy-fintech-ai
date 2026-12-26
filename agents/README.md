# agents

Python agents. Each is a skill (its method), plus read-only MCP tools (its data or rules), plus an eval suite (its proof). They draft and advise; people decide.

## Agents

- [growth-analyst](growth-analyst/) (R9): "why did metric X move?" over the Quillfinch data, with every number grounded. Live smoke eval (3 cases) passes all thresholds on runs 2 and 3, after a rule fix following a failed run 1 (see STATUS).
- [commercial-analyst](commercial-analyst/) (R10): "where are we losing money?" across partners, FX corridors and disputes, ranked by pounds lost. Live smoke eval (5 cases) passes all thresholds on runs 2 and 3, after a rule fix following a failed run 1 (see STATUS).

## Planned

- R11 [finprom-reviewer](finprom-reviewer/) (v0.2, in design)
- [advice-boundary-guard](advice-boundary-guard/) (after the first 15)

Live state: [STATUS.md](../STATUS.md) · acceptance criteria: [docs/strategy.md §6](../docs/strategy.md#6-the-initial-15-resources)
