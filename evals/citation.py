"""Citation check: every rule an answer cites must exist in the rule pack, quoted word for word.

    from citation import check, load_pack
    result = check(answer, load_pack("jurisdictions/uk-fca"), question="...")
    result["passed"], result["problems"]

An answer cites a rule as a quote followed by its ID:  "exact words" [FSMA-2000-s21(1)]
Stdlib only. See evals/README.md for the matching rules and known limitations.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIN_WORDS = 4  # shorter quotes ("is true") match almost anything
CITATION = re.compile(r"\[([A-Z][^\[\]\n]*\d[^\[\]\n]*)\]")
# Rules named in prose: pack-style IDs, FCA sourcebooks, Principles and the Consumer Duty, and
# sections, articles or regulations. "it's 21%" is not section 21.
MENTION = re.compile(
    r"(?<!')\b(?:[A-Z]{2,}-\d{4}-s\d+\w*(?:\(\w+\))*"
    r"|(?i:(?:COBS|BCOBS|ICOBS|MCOB|CONC|PRIN|SYSC|PERG|DISP|CASS)\s?\d+[\w.]*\w)"
    r"|[Pp]rinciples?\s\d+|Consumer\sDuty"
    r"|(?:[Ss]ections?|[Ss]\.?|[Aa]rticles?|[Rr]egulations?)\s?\d+\w*(?:\(\w+\))*)"
)


def load_pack(folder: str | Path) -> dict[str, dict]:
    """Rules by ID, from every JSON file in a pack folder. Relative paths start at the repo root."""
    rules = [r for f in sorted((ROOT / folder).glob("*.json")) for r in json.loads(f.read_bytes())]
    if not rules:
        raise ValueError(f"No rules found in {folder}")
    return {r["id"]: r for r in rules}


def _plain(text: str) -> str:
    """Straighten quote marks, drop markdown quote, bold and code marks, collapse spacing."""
    text = re.sub("[“”]", '"', re.sub("[‘’]", "'", text))
    text = re.sub(r"^[ \t]*>[ \t]?", "", text, flags=re.MULTILINE)
    text = re.sub("[*`]", "", text)
    return re.sub(r"[^\S\n]+", " ", re.sub(r"(?<!\n)\n(?!\n)", " ", text))


def _is_verbatim(quote: str, rule: str) -> bool:
    quote = quote.strip().rstrip(".,;")
    if len(quote.split()) < MIN_WORDS:
        return False
    return re.search(rf"(?<!\w){re.escape(quote)}(?!\w)", _plain(rule)) is not None


def _quotes_ending_at(text: str, end: int) -> list[str]:
    """Possible quotes that close just before `end`, longest first. Rules contain quote marks
    themselves, so an opening mark must look like one and leave no earlier mark unpaired."""
    before = text[:end].rstrip(" \n.,;:(—–-")
    if not before.endswith('"'):
        return []
    close = len(before) - 1
    paragraph = before.rfind("\n\n") + 1
    marks = [m.start() for m in re.finditer('"', before[:close]) if m.start() >= paragraph]
    return [
        text[m + 1 : close]
        for i, m in enumerate(marks)
        if i % 2 == 0 and re.match(r'[\w("]', text[m + 1]) and not (m and text[m - 1].isalnum())
    ]


def _covers(rule: dict, mention: str) -> bool:
    """'section 21', 's21(1)' and the ID itself are covered by a verified 'section 21(1)'."""
    named = re.sub(r"^s\.?\s?(?=\d)", "section ", mention.lower())
    return any(re.match(re.escape(named) + r"(?!\w)", rule[k].lower()) for k in ("provision", "id"))


def check(answer: str, pack: dict[str, dict], question: str = "", minimum: int = 0) -> dict:
    """Passes if every rule cited or named is in the pack and quoted exactly at least once, and
    at least `minimum` citations are verified. Rules named in the question may be repeated."""
    text, asked = _plain(answer), _plain(question)
    verified: list[str] = []
    problems, rest = [], text
    for m in CITATION.finditer(text):
        rule_id = m[1].strip()
        quotes = _quotes_ending_at(text, m.start())
        match = next(
            (q for q in quotes if rule_id in pack and _is_verbatim(q, pack[rule_id]["text"])), None
        )
        if match is not None:
            verified.append(rule_id)
        elif rule_id not in pack:
            problems.append({"cited": rule_id, "why": "not in the rule pack"})
        elif quotes:
            problems.append({"cited": rule_id, "why": "quote doesn't match the rule"})
        elif rule_id not in verified:
            problems.append({"cited": rule_id, "why": "no quote before the citation"})
        quote = match if match is not None else (quotes[-1] if quotes else "")
        start = text.rfind(quote, 0, m.start()) if quote else m.start()
        rest = rest[:start] + " " * (m.end() - start) + rest[m.end() :]
    for m in MENTION.finditer(rest):
        covered = any(_covers(pack[r], m[0]) for r in verified)
        if not covered and m[0].lower() not in asked.lower():
            problems.append({"cited": m[0], "why": "named without a verified citation"})
    return {
        "passed": not problems and len(verified) >= minimum,
        "problems": problems,
        "verified": verified,
    }
