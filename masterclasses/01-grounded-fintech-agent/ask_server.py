"""Checkpoint 3: call the fintech-data MCP server the way an agent does, over stdio."""

import asyncio
import os
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

ROOT = Path(__file__).resolve().parents[2]
SERVER = ROOT / "mcp" / "fintech-data" / "server.py"
WEEKS = {"weeks": [40, 48], "baseline_weeks": [30, 39]}


async def main() -> None:
    # The child process gets no environment by default; pass the dataset location through.
    env = {k: os.environ[k] for k in ("QUILLFINCH_DATA",) if k in os.environ}
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], env=env)
    async with Client(params) as c:
        r = await c.call_tool("query_metric", {"metric": "activation_rate", **WEEKS})
        row = r.structured_content["rows"][0]
        print("activation:", row["baseline_value"], "->", row["value"], "change", row["change"])

        r = await c.call_tool(
            "decompose_change", {"metric": "activation_rate", "dimension": "channel", **WEEKS}
        )
        s = r.structured_content
        print(
            "decomposed:", "change", s["change"], "mix", s["mix_effect"], "rate", s["rate_effect"]
        )

        r = await c.call_tool("query_metric", {"metric": "made_up_metric"})
        print("bad input rejected:", r.is_error)


if __name__ == "__main__":
    asyncio.run(main())
