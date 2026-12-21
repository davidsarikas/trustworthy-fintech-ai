"""Checkpoint 4: the grounding check flags a number that no tool returned."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "evals"))
from grounding import check  # noqa: E402

TOOL_RESULT = {
    "rows": [{"value": 0.3526, "n": 8502, "baseline_value": 0.4151, "relative_change": -0.1506}]
}
ANSWER = "Activation fell from 0.4151 to 0.3526, a 15% drop, across 9,000 signups."

result = check(ANSWER, [TOOL_RESULT])
print("passed:", result["passed"])
print("ungrounded:", result["ungrounded"])
