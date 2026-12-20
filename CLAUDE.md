@AGENTS.md

## Claude Code specifics

- Follow AGENTS.md. This file only adds what's specific to Claude Code.
- **Verify before claiming.** Run `pytest` (and the resource's own quickstart) before you say anything works. Paste real output into STATUS.md, and never summarise output from memory.
- **Fresh-clone check before any release:** clone into a temp dir, follow the README exactly, and record the result in STATUS.md.
- **MCP:** register the data server with `claude mcp add fintech-data -- python mcp/fintech-data/server.py` once it exists.
- **Skills:** test a skill by installing it to `.claude/skills/` in a scratch project, not by reading it.
- Ask David before pushing, tagging, publishing the profile README, or changing positioning in `docs/strategy.md`.
