# evals

Eval packs and checks for financial AI, with published results: pass rates, cost per task, latency and known failure modes.

## Planned

- R12 minimal harness: JSONL cases, deterministic checks first, replay mode with no API key (v0.1)
- R13 grounding check: every number must match a tool result (v0.1)
- Citation check: every cited rule must exist in a rule pack, quoted exactly (v0.2)

Live state: [STATUS.md](../STATUS.md) · acceptance criteria: [docs/strategy.md §6](../docs/strategy.md#6-the-initial-15-resources)
