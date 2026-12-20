# Contributing

Contributions open with the first release. The bar is **small, tested and useful** over big and generic.

## Most welcome

- **Jurisdiction rule packs**, with the source URL, retrieval date and reuse terms for every excerpt
- **Labelled synthetic eval cases**, especially inputs where an agent gets a number or a rule wrong
- **Bug reports** with exact steps from a fresh clone
- A new skill or agent, **after** opening an issue that describes the job it does and how it would be evaluated

## Rules

1. Synthetic data only. **Never submit confidential, customer or employer material**, even anonymised.
2. Cite every rule excerpt.
3. Keep pull requests small. Each one passes `ruff check` and `pytest`, and updates `STATUS.md` if a resource's state changes.
4. Read [AGENTS.md](AGENTS.md) and [docs/standards.md](docs/standards.md). They apply to people too.
5. Don't add dependencies without saying why the stdlib isn't enough.

By contributing, you agree that your contribution is licensed under this repository's licences (Apache-2.0 for code, CC BY 4.0 for docs and data).
