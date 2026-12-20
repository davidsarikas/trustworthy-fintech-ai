# Security policy

Please report vulnerabilities privately via GitHub Security Advisories ("Report a vulnerability" on the Security tab). Don't open public issues for security problems. Never include real customer data, credentials or API keys in issues or pull requests.

## In scope

- MCP servers in `mcp/`, especially anything that lets a tool write, execute code, read outside its data, or return unbounded output
- Agents in `agents/`, especially prompt-injection paths that lead an agent to take actions, state ungrounded figures, or cite rules that don't exist
- Secrets or real personal data committed by mistake

## Not in scope

Datasets in `datasets/` are entirely synthetic, so "exposed customer data" in them is not a vulnerability.
