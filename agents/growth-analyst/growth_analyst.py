#!/usr/bin/env python3
"""growth-analyst (R9): answers "why did metric X move?" with the growth-diagnosis skill as its
instructions and the fintech-data MCP server as its only source of numbers.

    python agents/growth-analyst/growth_analyst.py ask "Why did activation fall after week 40?"
    python agents/growth-analyst/growth_analyst.py eval            # live run of evals/cases.jsonl

Live runs call the Claude API (credentials from `ant auth login` or ANTHROPIC_API_KEY) and
record every tool result, so the grounding check can replay them offline.
"""

from __future__ import annotations

import argparse
import asyncio
import datetime
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKILL = ROOT / "skills" / "growth-diagnosis" / "SKILL.md"
SERVER = ROOT / "mcp" / "fintech-data" / "server.py"
EVALS = HERE / "evals"
MODEL, EFFORT, MAX_TURNS = "claude-opus-5-5", "high", 20

# USD per million tokens: input, output, cache write (5-minute TTL), cache read.
# Source: Claude API pricing, checked 20 Dec 2026. Unknown models get cost_usd = None.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 5.00, 0.20),
    "claude-opus-5-6": (4.00, 20.00, 5.00, 0.20),  # checked 26 Dec 2026
}
# Only the tools this agent was evaluated with, even if the server offers more.
TOOLS = ("describe_dataset", "query_metric", "funnel", "decompose_change")

AGENT_RULES = """

## Your situation

You are growth-analyst, answering a product team's question about Quillfinch, a fictional
UK/EU payments and FX app. All of its data is synthetic. Your only data source is the
fintech-data tools. Follow the method above.

Every number in your answer must be copied exactly from a tool result in this conversation,
in the same units or as a percentage of a fraction the tool returned. Don't compute
differences, ratios or shares yourself: call a tool that returns them. Week numbers are fine
to quote. This rule covers every part of the answer, including suggested checks and next
steps: write "re-run once the cohort is older", not "re-run in 3-4 weeks" or "at 14 days".
You advise; you don't decide or recommend spending, pricing or compliance actions.
"""


def system_prompt(skill: Path = SKILL, rules: str = AGENT_RULES) -> str:
    text = skill.read_text(encoding="utf-8")
    body = text.split("---", 2)[2] if text.startswith("---") else text  # drop frontmatter
    return body.strip() + rules


def cost_usd(model: str, usage: Any) -> float | None:
    p = PRICES.get(model)
    if p is None:
        return None
    tokens = (
        usage.input_tokens,
        usage.output_tokens,
        getattr(usage, "cache_creation_input_tokens", 0) or 0,
        getattr(usage, "cache_read_input_tokens", 0) or 0,
    )
    return sum(t * price for t, price in zip(tokens, p, strict=True)) / 1e6


async def run(
    question: str,
    client: Any = None,
    model: str = MODEL,
    effort: str = EFFORT,
    max_turns: int = MAX_TURNS,
    system: str | None = None,
    allowed: tuple[str, ...] = TOOLS,
) -> dict[str, Any]:
    """Answer one question. Returns a run record in the harness's runs.jsonl shape."""
    from mcp import Client, StdioServerParameters

    if client is None:
        import anthropic

        client = anthropic.AsyncAnthropic()
    env = {k: v for k, v in os.environ.items() if k == "QUILLFINCH_DATA"}
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env=env)
    record: dict[str, Any] = {"question": question, "tool_calls": [], "tool_results": []}
    cost: float | None = 0.0
    tokens = {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0}
    start = time.monotonic()
    async with Client(params) as mcp:
        tools = [
            {"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
            for t in (await mcp.list_tools()).tools
            if t.name in allowed
        ]
        messages: list[dict[str, Any]] = [{"role": "user", "content": question}]
        for turn in range(1, max_turns + 1):  # noqa: B007 (turn is recorded after the loop)
            resp = await client.beta.messages.create(
                model=model,
                max_tokens=16000,
                system=system or system_prompt(),
                tools=tools,
                messages=messages,
                output_config={"effort": effort},
                cache_control={"type": "ephemeral"},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
            u = resp.usage
            tokens["input"] += u.input_tokens
            tokens["output"] += u.output_tokens
            tokens["cache_write"] += getattr(u, "cache_creation_input_tokens", 0) or 0
            tokens["cache_read"] += getattr(u, "cache_read_input_tokens", 0) or 0
            c = cost_usd(resp.model, u)
            cost = None if cost is None or c is None else cost + c
            if resp.stop_reason == "refusal":
                break
            messages.append({"role": "assistant", "content": resp.content})
            uses = [b for b in resp.content if b.type == "tool_use"]
            if resp.stop_reason != "tool_use" or not uses:
                break
            results = []
            for b in uses:
                r = await mcp.call_tool(b.name, b.input)
                text = "\n".join(getattr(x, "text", "") for x in r.content)
                record["tool_calls"].append({"name": b.name, "input": b.input, "error": r.is_error})
                if not r.is_error and r.structured_content is not None:
                    record["tool_results"].append(r.structured_content)
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": b.id,
                        "content": text,
                        "is_error": r.is_error,
                    }
                )
            messages.append({"role": "user", "content": results})
    answer = "".join(b.text for b in resp.content if b.type == "text").strip()
    record.update(
        answer=answer,
        model=resp.model,
        effort=effort,
        stop_reason=resp.stop_reason,
        turns=turn,
        latency_ms=round((time.monotonic() - start) * 1000),
        cost_usd=None if cost is None else round(cost, 6),
        tokens=tokens,
        recorded=datetime.date.today().isoformat(),
    )
    return record


async def run_eval(cases_path: Path, out_path: Path, **kw) -> None:
    cases = [json.loads(line) for line in cases_path.read_text().splitlines() if line.strip()]
    with out_path.open("w", encoding="utf-8") as f:

        async def one(case: dict) -> None:
            rec = await run(case["question"], **kw)
            f.write(json.dumps({"case_id": case["id"], **rec}, ensure_ascii=False) + "\n")
            f.flush()
            print(f"{case['id']}: {rec['turns']} turns, {rec['latency_ms']} ms, ${rec['cost_usd']}")

        await asyncio.gather(*(one(c) for c in cases))


def main(argv=None, evals: Path = EVALS, model: str = MODEL, about: str = __doc__, **agent) -> int:
    """The command line. commercial-analyst reuses it with its own cases, model and `agent` args."""
    ap = argparse.ArgumentParser(description=about.splitlines()[0])
    ap.add_argument("--model", default=model)
    ap.add_argument("--effort", default=EFFORT)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ask").add_argument("question")
    ev = sub.add_parser("eval")
    ev.add_argument("--cases", type=Path, default=evals / "cases.jsonl")
    ev.add_argument("--out", type=Path, default=evals / "runs.jsonl")
    a = ap.parse_args(argv)
    kw = {"model": a.model, "effort": a.effort, **agent}
    if a.cmd == "ask":
        rec = asyncio.run(run(a.question, **kw))
        print(rec["answer"])
        print(
            f"\n[{rec['model']}, {rec['turns']} turns, {rec['latency_ms']} ms, ${rec['cost_usd']}]",
            file=sys.stderr,
        )
        return 0
    asyncio.run(run_eval(a.cases, a.out, **kw))
    sys.path.insert(0, str(ROOT / "evals"))
    from harness import main as harness

    thresholds = json.loads((evals / "thresholds.json").read_text())
    mins = [x for k, v in thresholds.items() for x in ("--min", f"{k}={v}")]
    report = str(a.out.with_suffix(".md"))
    return harness(["--cases", str(a.cases), "--runs", str(a.out), *mins, "--report", report])


NO_CREDENTIALS = (
    "No Claude API credentials found. Run `ant auth login` (Anthropic's CLI) or set "
    "ANTHROPIC_API_KEY, then try again. Offline tests need neither: run `pytest agents`."
)


def _leaves(e: BaseException) -> list[BaseException]:
    if isinstance(e, BaseExceptionGroup):
        return [x for sub in e.exceptions for x in _leaves(sub)]
    return [e]


def cli(entry=main) -> None:
    try:
        sys.exit(entry())
    except BaseExceptionGroup as e:  # the MCP client wraps errors in task groups
        if any("authentication method" in str(x) for x in _leaves(e)):
            sys.exit(NO_CREDENTIALS)
        raise


if __name__ == "__main__":
    cli()
