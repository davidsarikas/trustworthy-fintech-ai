#!/usr/bin/env python3
"""Split a change in a rate into mix, rate and interaction effects, by segment.

overall rate = sum(share_i * rate_i), so the change from baseline (0) to current (1) is
  mix         = sum((share1_i - share0_i) * rate0_i)    segments' sizes changed
  rate        = sum(share0_i * (rate1_i - rate0_i))     segments' own rates changed
  interaction = sum((share1_i - share0_i) * (rate1_i - rate0_i))
and mix + rate + interaction equals the overall change exactly.

    python mix_rate.py input.json      # {"baseline": {seg: [n, rate]}, "current": {...}}

Stdlib only. n is each segment's denominator (e.g. signups for activation rate).
"""

from __future__ import annotations

import json
import sys


def decompose(baseline: dict[str, tuple[int, float]], current: dict[str, tuple[int, float]]):
    """Return per-segment and total effects. Segments missing on one side count as n=0."""
    segs = sorted(set(baseline) | set(current))
    n0 = sum(baseline.get(s, (0, 0.0))[0] for s in segs)
    n1 = sum(current.get(s, (0, 0.0))[0] for s in segs)
    if not n0 or not n1:
        raise ValueError("Both periods need at least one observation.")
    rows, total = [], {"mix": 0.0, "rate": 0.0, "interaction": 0.0}
    for s in segs:
        c0, r0 = baseline.get(s, (0, 0.0))
        c1, r1 = current.get(s, (0, 0.0))
        r0 = r1 if c0 == 0 else r0  # a new or vanished segment has no rate change, only mix
        r1 = r0 if c1 == 0 else r1
        s0, s1 = c0 / n0, c1 / n1
        row = {
            "segment": s,
            "baseline_share": s0,
            "share": s1,
            "baseline_rate": r0,
            "rate": r1,
            "mix_effect": (s1 - s0) * r0,
            "rate_effect": s0 * (r1 - r0),
            "interaction_effect": (s1 - s0) * (r1 - r0),
        }
        for k in total:
            total[k] += row[f"{k}_effect"]
        rows.append(row)
    overall0 = sum(r["baseline_share"] * r["baseline_rate"] for r in rows)
    overall1 = sum(r["share"] * r["rate"] for r in rows)
    return {
        "baseline_rate": overall0,
        "rate": overall1,
        "change": overall1 - overall0,
        "mix_effect": total["mix"],
        "rate_effect": total["rate"],
        "interaction_effect": total["interaction"],
        "segments": rows,
    }


if __name__ == "__main__":
    data = json.load(open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin)
    print(json.dumps(decompose(data["baseline"], data["current"]), indent=2))
