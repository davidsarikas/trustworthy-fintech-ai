"""R9 offline tests: the agent loop against a scripted model and the real MCP server, cost
accounting, and replay of recorded live runs against the suite's thresholds. No API key."""

import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import anyio
import growth_analyst as ga
import pytest

sys.path.insert(0, str(ga.ROOT / "evals"))
from grounding import check  # noqa: E402
from harness import main as harness  # noqa: E402

USAGE = NS(
    input_tokens=1000, output_tokens=200, cache_creation_input_tokens=0, cache_read_input_tokens=500
)


class ScriptedClient:
    """Stands in for anthropic.AsyncAnthropic: returns canned responses, records requests."""

    def __init__(self, responses):
        self.responses, self.requests = list(responses), []
        self.beta = NS(messages=NS(create=self.create))

    async def create(self, **kw):
        self.requests.append({**kw, "messages": list(kw["messages"])})  # as sent
        return self.responses.pop(0)


def reply(*blocks, stop="end_turn"):
    return NS(content=list(blocks), stop_reason=stop, usage=USAGE, model="claude-opus-5-5")


def tool_use(id_, name, input_):
    return NS(type="tool_use", id=id_, name=name, input=input_)


@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("quillfinch")
    gen = ga.ROOT / "datasets" / "quillfinch" / "generate.py"
    subprocess.run(
        [sys.executable, gen, "--seed", "42", "--out", out], check=True, capture_output=True
    )
    return out


def run_scripted(responses, data_dir, monkeypatch):
    monkeypatch.setenv("QUILLFINCH_DATA", str(data_dir))
    client = ScriptedClient(responses)
    return anyio.run(lambda: ga.run("Why did activation fall?", client=client)), client


def test_loop_records_real_tool_results_and_cost(data_dir, monkeypatch):
    args = {"metric": "activation_rate", "weeks": [40, 48], "baseline_weeks": [30, 39]}
    rec, client = run_scripted(
        [
            reply(tool_use("t1", "query_metric", args), stop="tool_use"),
            reply(NS(type="text", text="Activation fell to 35.3% from 41.5%.")),
        ],
        data_dir,
        monkeypatch,
    )
    assert rec["answer"] == "Activation fell to 35.3% from 41.5%."
    assert rec["tool_results"][0]["rows"][0]["value"] == 0.3526  # from the real server
    assert rec["turns"] == 2 and rec["stop_reason"] == "end_turn"
    # 2 x (1000 x $4 + 200 x $20 + 500 x $0.20) per million tokens
    assert rec["cost_usd"] == pytest.approx(2 * (4000 + 4000 + 100) / 1e6)
    sent = client.requests[1]["messages"][-1]["content"][0]
    assert sent["tool_use_id"] == "t1" and sent["is_error"] is False
    assert {t["name"] for t in client.requests[0]["tools"]} >= {"query_metric", "decompose_change"}
    assert check(rec["answer"], rec["tool_results"])["passed"]


def test_tool_errors_go_back_to_the_model_but_not_into_results(data_dir, monkeypatch):
    rec, client = run_scripted(
        [
            reply(tool_use("t1", "query_metric", {"metric": "nope"}), stop="tool_use"),
            reply(NS(type="text", text="I couldn't find that metric.")),
        ],
        data_dir,
        monkeypatch,
    )
    assert rec["tool_results"] == [] and rec["tool_calls"][0]["error"] is True
    assert client.requests[1]["messages"][-1]["content"][0]["is_error"] is True


def test_system_prompt_is_the_skill_plus_agent_rules():
    text = ga.system_prompt()
    assert text.startswith("# Growth diagnosis") and "name: growth-diagnosis" not in text
    assert "copied exactly from a tool result" in text


def test_unknown_model_has_no_cost():
    assert ga.cost_usd("some-other-model", USAGE) is None


def test_replay_reproduces_the_recorded_report(tmp_path):
    # Offline replay: re-score the recorded live run with no API key and get the same report.
    # Whether that run met its thresholds is recorded in STATUS.md, not asserted here.
    runs, recorded = ga.EVALS / "runs.jsonl", ga.EVALS / "runs.md"
    if not runs.exists():
        pytest.skip("No recorded live run yet: run `growth_analyst.py eval` with API access.")
    thresholds = json.loads((ga.EVALS / "thresholds.json").read_text())
    mins = [x for k, v in thresholds.items() for x in ("--min", f"{k}={v}")]
    out = tmp_path / "replay.md"
    args = ["--cases", str(ga.EVALS / "cases.jsonl"), "--runs", str(runs), "--report", str(out)]
    harness([*args, *mins])
    assert out.read_text() == recorded.read_text()


def test_cases_cover_the_growth_patterns():
    cases = [json.loads(x) for x in Path(ga.EVALS / "cases.jsonl").read_text().splitlines()]
    assert {c["pattern"] for c in cases} == {"P1", "P2", "A1"}
    assert all(any(ch["type"] == "grounding" for ch in c["checks"]) for c in cases)
