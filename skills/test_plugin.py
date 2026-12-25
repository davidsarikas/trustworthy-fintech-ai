"""The Claude Code plugin must list every skill in this folder, and nothing that's missing."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_plugin_lists_every_skill():
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    (plugin,) = market["plugins"]
    source = ROOT / plugin["source"]
    listed = {(source / s).resolve() for s in plugin["skills"]}
    assert listed == {p.parent.resolve() for p in source.glob("*/SKILL.md")}
