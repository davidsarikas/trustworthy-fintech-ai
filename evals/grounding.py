"""Grounding check (R13): every number in an answer must match a number in that run's tool
results, at the precision the answer wrote it.

    from grounding import check
    result = check(answer, tool_results, question="...")
    result["passed"], result["numbers"]

Stdlib only. See evals/README.md for the matching rules and known limitations.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

# Spans that contain digits but aren't claims: ISO dates, and IDs such as P07, EXP-01, Q4, R13.
SKIP = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b[A-Za-z]+-?\d+\b")
NUMBER = re.compile(
    r"(?<![\w.\-])(?P<sign>[-−])?(?P<cur>[£$€])?(?P<num>\d{1,3}(?:,\d{3})+|\d+)(?P<dec>\.\d+)?"
    r"\s?(?P<unit>%|pp|x|k|m|bn)?(?![\w])",
    re.IGNORECASE,
)
SCALE = {"k": 1e3, "m": 1e6, "bn": 1e9}
SMALL_INT = 10  # bare integers up to this ("top 3", "2 segments") are exempt by default


def numbers_in(text: str) -> list[dict]:
    """Every numeric claim in text, with its value as written and its decimal places."""
    text = SKIP.sub(lambda m: " " * len(m.group()), text)
    out = []
    for m in NUMBER.finditer(text):
        dec = m["dec"] or ""
        value = float(m["num"].replace(",", "") + dec)
        unit = (m["unit"] or "").lower()
        out.append({
            "text": m.group().strip(),
            "value": value,
            "decimals": len(dec) - 1 if dec else 0,
            "unit": unit,
            "currency": bool(m["cur"]),
            "negative": bool(m["sign"]),
        })  # fmt: skip
    return out


def values_in(obj: Any) -> list[float]:
    """Every number anywhere in a JSON-like structure (numeric strings included)."""
    if isinstance(obj, bool):
        return []
    if isinstance(obj, int | float):
        return [float(obj)]
    if isinstance(obj, str):
        try:
            return [float(obj.replace(",", ""))]
        except ValueError:
            return []
    if isinstance(obj, dict):
        obj = obj.values()
    if isinstance(obj, list | tuple) or hasattr(obj, "__iter__"):
        return [v for item in obj for v in values_in(item)]
    return []


def _matches(claim: dict, v: float) -> bool:
    tol = 0.5 * 10 ** -claim["decimals"] + 1e-9
    a, unit = claim["value"], claim["unit"]
    v = abs(v)  # "fell by 6.2pp" and "-6.2pp" both quote change = -0.062
    if unit in ("%", "pp"):
        candidates = (v * 100, v)  # rate as a fraction, or already in percent
    elif unit in SCALE:
        candidates = (v / SCALE[unit],)
    else:
        candidates = (v,)
    return any(abs(c - a) <= tol for c in candidates)


def check(
    answer: str,
    tool_results: Any,
    question: str = "",
    allow: Iterable[float] = (),
    small_int: int = SMALL_INT,
) -> dict:
    """Grounded = matches a tool value, a number in the question, or an allowed value."""
    pool = values_in(tool_results)
    context = [c["value"] for c in numbers_in(question)] + [float(a) for a in allow]
    numbers = []
    for claim in numbers_in(answer):
        plain_int = not (claim["decimals"] or claim["unit"] or claim["currency"])
        if plain_int and claim["value"] <= small_int:
            status = "exempt"
        elif any(_matches(claim, v) for v in pool):
            status = "grounded"
        elif any(abs(claim["value"] - c) < 1e-9 for c in context):
            status = "from_question"
        else:
            status = "ungrounded"
        numbers.append({**claim, "status": status})
    return {
        "passed": all(n["status"] != "ungrounded" for n in numbers),
        "ungrounded": [n["text"] for n in numbers if n["status"] == "ungrounded"],
        "numbers": numbers,
    }
