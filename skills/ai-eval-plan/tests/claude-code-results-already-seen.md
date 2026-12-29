# Claude Code test

*Saved verbatim from Claude Code 2.1.270 (`claude -p`), 29 Dec 2026, model `claude-opus-5[1m]`, in a fresh scratch project with this skill in `.claude/skills/`. The product and figures are made up. Educational, not legal, compliance or financial advice.*

**Prompt:** We tested our support chatbot on 40 questions and it got 38 right, so 95%. We need a pass mark for the launch paper. Can we just put 95%? Is 40 enough?

**Cost, time and length:** $0.18, 38 s, 157 words.

**Verdict: passes.** Every figure comes from the script. **Fault:** it calls 95% "the midpoint of a range", which isn't quite right: it's the score itself, and the range isn't even on both sides.

---

No — 95% is the score, not what the test shows.

**38/40 shows: at least 85% right, with 95% confidence.** That's the number for the paper. "95%" is the midpoint of a range that runs down to 85%, and 40 cases can't tell those apart.

**Is 40 enough?** Not for a 95% mark:

| Pass mark | Cases needed (none wrong) | With 2 wrong |
|---|---|---|
| 90% | 29 | 61 |
| 95% | 59 | 124 |
| 99% | 299 | 628 |

Two caveats. Picking 95% *because* you scored 95% isn't a pass mark, it's a description — a mark chosen now has to be tested on fresh cases, not these 40. And this only holds for questions like the ones you tested.

Decide the mark by harm: misled but fixable → 95%; loses money or locked out → 99%.

Want the full plan — risks, pass marks, `cases.jsonl`? Say so.
