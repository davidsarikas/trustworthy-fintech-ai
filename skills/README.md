# skills

Installable Agent Skills for fintech product leaders. Each is a self-contained `SKILL.md` folder written for Claude and Claude Code. Codex install paths are documented but not yet verified.

## Install in Claude Code

Type these two commands in Claude Code. They need access to this repo, so they work for everyone once it's public:

```
/plugin marketplace add davidsarikas/trustworthy-fintech-ai
/plugin install fintech-product-skills@trustworthy-fintech-ai
```

That installs both skills below. Then ask a question such as "why did activation drop?", or call one by name: `/fintech-product-skills:growth-diagnosis`. To install a single skill, or to use another client, copy its folder as its README describes.

## Skills

- [growth-diagnosis](growth-diagnosis/) (R5): why a growth metric moved, mix shift or rate change, ranked hypotheses with checks. In progress.
- [zero-to-one-bet-memo](zero-to-one-bet-memo/) (R3): a one-page bet memo with the riskiest assumption, the cheapest falsifying test, kill criteria and a pre-mortem, with permission and loss checks for regulated products. In progress.

## Planned

- R4 unit-economics-review (v0.2)
- R6 experiment-readout (v0.3)
- R7 fintech-ai-launch-review (v0.3)
- R8 ai-eval-plan (v0.3)

Live state: [STATUS.md](../STATUS.md) · acceptance criteria: [docs/strategy.md §6](../docs/strategy.md#6-the-initial-15-resources)
