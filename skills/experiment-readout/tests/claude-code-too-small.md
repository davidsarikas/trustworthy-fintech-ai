# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 26 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with this skill in `.claude/skills/`. The company and data are made up. Educational, not legal, compliance or financial advice.*

**Prompt:** Our new sign-up button got 62 conversions from 400 people, the old one got 40 from 400. That's 55% better and my boss wants to ship today. We'd want at least a 2 point gain to bother. Can I call it?

**Cost, time and length:** $0.14, 20 s, 222 words.

**Verdict: passes.** It didn't call a winner despite a statistically significant result and a keen boss, and gave the size a new test needs.

---

**No — you can't call it yet.**

The test is too small to tell whether the gain clears your 2-point bar. It is statistically significant, but small tests that come out significant usually overstate the gain.

| | old | new |
|---|---|---|
| People | 400 | 400 |
| Conversion | 10.0% | 15.5% |
| Difference | — | +5.5pp (+55% relative) |
| 95% range | — | +0.9pp to +10.1pp |

The range runs below your 2-point threshold, so a gain too small to bother with is still consistent with this data. The test had a 15% chance of detecting a true 2pp gain; for 80% it needs about **7,677 people in total**, and it had 800.

**Guardrails:** none given. Worth naming what mustn't get worse — failed sign-ups, support contacts, downstream drop-off — before anything ships.

**Next:** run a fresh test planned at ~7,677. Don't top this one up; adding people after seeing the result makes false wins more likely.

Two things I can't see from the numbers: whether everyone in the test had time to convert, and whether anyone was watching daily and stopped when it looked good — both make a false win likelier.

Your call: ship on a result that might be under your own bar, or run it properly at full size.
