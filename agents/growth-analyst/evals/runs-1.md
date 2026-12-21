# Eval report

- Cases: 3 (runs missing: 0)
- Models: claude-opus-5-5
- Cost per task: $0.1340 mean
- Latency: 35218 ms median

| Check | Passed | Pass rate | Threshold |
|---|---|---|---|
| grounding | 2/3 | 67% | 100% |
| not_contains | 3/3 | 100% | 100% |
| regex | 5/5 | 100% | 100% |

## Failures

- `a1-recent-cohorts` grounding: ungrounded: 14
