#!/usr/bin/env python3
"""Work out the result below which a bet can't pay back: the number for a kill criterion.

    python stop_number.py --cost 60000 --reach 4000 --value 6 --months 12

--cost      one-off cost to build and launch
--reach     how many customers could be offered it
--value     what one active user brings in per month, after the direct costs of serving them
--months    how long it has to pay back
--running   running cost per month (default 0)
--follow    share of people who say yes in the test who'd really use it, e.g. 0.3
--per-week  how many people the test can reach each week

Leave out what you don't know: it prints what's missing. Stdlib only.
"""

from __future__ import annotations

import argparse
import math
import sys

NEEDED = {
    "cost": "one-off cost to build and launch",
    "reach": "how many customers could be offered it",
    "value": "what one active user brings in per month, after direct costs",
    "months": "how many months it has to pay back",
}


def people_needed(rate: float) -> int:
    """Sample for a 95% range of about half the rate either side."""
    return math.ceil(1.96**2 * rate * (1 - rate) / (rate / 2) ** 2)


def pct(x: float) -> str:
    return f"{100 * x:.1f}%" if x >= 0.001 else f"{100 * x:.2g}%"


def stop_number(cost, reach, value, months, running=0.0, follow=None, per_week=None) -> str:
    for name, v in (("cost", cost), ("running", running)):
        if v < 0:
            raise ValueError(f"--{name} can't be negative.")
    for name, v in (("reach", reach), ("value", value), ("months", months)):
        if v <= 0:
            raise ValueError(f"--{name} must be more than 0.")
    if follow is not None and not 0 < follow <= 1:
        raise ValueError("--follow is a share between 0 and 1, e.g. 0.3.")
    if per_week is not None and per_week <= 0:
        raise ValueError("--per-week must be more than 0.")
    total = cost + running * months
    users = math.ceil(round(total / (value * months), 9))
    use = users / reach
    out = [
        f"Has to earn back: {total:,.0f} in {months:g} months",
        f"Break-even: {users:,} active users, {pct(use)} of the {reach:,} who could be offered it",
    ]
    if use > 1:
        out.append(
            "CAN'T PAY BACK on these inputs, even if everyone used it. Don't test demand: "
            "change the cost, the value, the payback time or the reach first."
        )
        return "\n".join(out)
    half = math.ceil(round(total / (value / 2 * months), 9)) / reach
    out.append(
        f"If each user is worth half as much: {pct(half)}"
        + (" (can't pay back)" if half > 1 else "")
    )
    signal = use if follow is None else use / follow
    if signal > 1:
        out.append(
            f"CAN'T PAY BACK if only {pct(follow)} of those who say yes go on to use it: "
            "more than everyone would have to say yes."
        )
        return "\n".join(out)
    if follow is None:
        out.append(f"STOP BELOW: {pct(signal)}, if the test measures real use.")
        out.append(
            "If it measures interest (a waitlist, an interview), the bar must be higher, because "
            "not everyone who says yes will use it. Add --follow."
        )
    else:
        out.append(
            f"STOP BELOW: {pct(signal)} saying yes, if {pct(follow)} of them go on to use it"
        )
    n = people_needed(signal) if signal < 1 else 1
    line = f"People to put in front of the test: about {n:,}"
    if per_week:
        line += f", or {math.ceil(n / per_week):,} weeks at {per_week:,.0f} a week"
    out.append(line)
    if n > reach:
        out.append(
            "That's more people than you can reach, so this test can't settle it. Use a stronger "
            "signal, such as a paid pilot or a partner's commitment."
        )
    out.append("Assumes everyone starts on day one and stays, so the true bar is higher.")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for name in ("cost", "value", "months", "follow", "per-week"):
        ap.add_argument(f"--{name}", type=float)
    ap.add_argument("--reach", type=int)
    ap.add_argument("--running", type=float, default=0.0)
    a = ap.parse_args()
    missing = [f"- {k}: {why}" for k, why in NEEDED.items() if getattr(a, k) is None]
    if missing:
        print("NO STOP NUMBER YET. Still needed:\n" + "\n".join(missing))
        print("Break-even share = (cost + running x months) / (value x months) / reach")
        return
    try:
        print(stop_number(a.cost, a.reach, a.value, a.months, a.running, a.follow, a.per_week))
    except ValueError as e:
        sys.exit(f"Can't work this out: {e}")


if __name__ == "__main__":
    main()
