# Eval report

- Cases: 5 (runs missing: 0)
- Models: claude-opus-5-6
- Cost per task: $0.1688 mean
- Latency: 31316 ms median

| Check | Passed | Pass rate | Threshold |
|---|---|---|---|
| grounding | 2/5 | 40% | 100% |
| not_contains | 5/5 | 100% | 100% |
| regex | 10/10 | 100% | 100% |

## Failures

- `p3-partner-value` grounding: ungrounded: 2025, 2026
- `p4-corridor-margin` grounding: ungrounded: 2025
- `rank-the-leaks` grounding: ungrounded: 2025
