# skills

Installable Agent Skills for fintech product leaders. Each is a self-contained `SKILL.md` folder written for Claude and Claude Code. Codex install paths are documented but not yet verified.

## Install in Claude Code

Type these two commands in Claude Code. They need access to this repo, so they work for everyone once it's public:

```
/plugin marketplace add davidsarikas/trustworthy-fintech-ai
/plugin install fintech-product-skills@trustworthy-fintech-ai
```

That installs all the skills below. Then put a CSV in your project and ask "why did activation drop? The data is in signups.csv", or call one by name: `/fintech-product-skills:growth-diagnosis`. To install a single skill, or to use another client, copy its folder as its README describes.

## Skills

- [growth-diagnosis](growth-diagnosis/) (R5): give it a CSV export and it tells you why a conversion rate moved, when, and which segments are behind it. In progress.
- [zero-to-one-bet-memo](zero-to-one-bet-memo/) (R3): a one-page memo for a new idea, with a calculated stop number, the riskiest assumption and the cheapest test, plus permission and loss checks for regulated products. In progress.
- [unit-economics-review](unit-economics-review/) (R4): whether a customer, partner or segment earns back what they cost, how soon, and which assumption would change the answer. From a few figures or a CSV.
- [experiment-readout](experiment-readout/) (R6): whether an A/B test is valid, big enough and won. Refuses to name a winner when it isn't. From counts or a CSV.
- [fintech-ai-launch-review](fintech-ai-launch-review/) (R7): go or no-go for an AI feature, plus a policy file that says what it may do on its own. Not legal advice.
- [ai-eval-plan](ai-eval-plan/) (R8): what to test in an AI feature, on how many cases, and what counts as a pass. Writes a plan and starter cases for the [eval harness](../evals/).

Live state: [STATUS.md](../STATUS.md) · acceptance criteria: [docs/strategy.md §6](../docs/strategy.md#6-the-initial-15-resources)
