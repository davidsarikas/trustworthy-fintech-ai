"""R14 tests: every number in the filled examples must come from the data, and the weekly review
must match its script and use nothing that wasn't known at the time."""

import csv
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT / "evals")]
from grounding import check  # noqa: E402

NAMES = sorted(p.name for p in (HERE / "templates").glob("*.md"))
WEEK, WEEK_END = 44, date(2025, 1, 6) + timedelta(weeks=45)  # exclusive
BLOCK = re.compile(r"(<!-- start: .*? -->\n)(.*?)(<!-- end -->)", re.DOTALL)
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
# Dates and marked targets aren't claims about the data.
NOT_CLAIMS = re.compile(rf"(\d{{1,2}} )?({MONTHS}) \d{{4}}|\b20\d\d\b|`\[target: [^\]]+\]`")
ASK = """
import json, sys
sys.path.insert(0, sys.argv[1])
from server import query_metric
print(json.dumps([query_metric(**q) for q in json.load(sys.stdin)]))
"""


@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("quillfinch")
    gen = ROOT / "datasets" / "quillfinch" / "generate.py"
    subprocess.run(
        [sys.executable, gen, "--seed", "42", "--out", out], check=True, capture_output=True
    )
    return out


def run(args, data, **kw):
    env = {**os.environ, "QUILLFINCH_DATA": str(data)}
    p = subprocess.run(
        [sys.executable, *map(str, args)], capture_output=True, encoding="utf-8", env=env, **kw
    )
    assert p.returncode == 0, p.stderr
    return p.stdout


@pytest.fixture(scope="module")
def weekly(data_dir):
    return run([HERE / "weekly_review.py", "--week", WEEK], data_dir)


def test_every_template_has_an_example_with_the_same_sections():
    assert len(NAMES) == 4 and NAMES == sorted(p.name for p in (HERE / "examples").glob("*.md"))
    for name in NAMES:
        heads = [
            [h for h in re.findall(r"^## (.+)$", (HERE / d / name).read_text("utf-8"), re.M)]
            for d in ("templates", "examples")
        ]
        want = [h for h in heads[0] if "<" not in h]
        assert [h for h in heads[1] if h in want] == want, name


def test_weekly_example_is_the_scripts_output(weekly):
    text = (HERE / "examples" / "weekly-business-review.md").read_text("utf-8")
    assert BLOCK.search(text)[2].strip() == weekly.strip()


def test_weekly_review_uses_nothing_from_after_the_meeting(weekly, data_dir, tmp_path):
    """Delete every later row, then expect the same report."""
    for f in data_dir.glob("*.csv"):
        shutil.copy(f, tmp_path)
    dated = {"customers": "signup_date", "onboarding_events": "event_date"}
    dated |= {"transactions": "txn_date", "disputes": "opened_date"}
    for name, col in dated.items():
        rows = list(csv.DictReader((data_dir / f"{name}.csv").open(encoding="utf-8")))
        kept = [r for r in rows if r[col] < WEEK_END.isoformat()]
        assert len(kept) < len(rows)
        with (tmp_path / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0].keys())
            w.writeheader()
            w.writerows(kept)
    assert run([HERE / "weekly_review.py", "--week", WEEK], tmp_path) == weekly


@pytest.mark.parametrize("name", NAMES)
def test_every_number_in_an_example_is_in_its_sources(name, data_dir, weekly):
    text = (HERE / "examples" / name).read_text("utf-8")
    prose = NOT_CLAIMS.sub(" ", BLOCK.sub("", text).split("## Where the numbers come from")[0])
    if name == "weekly-business-review.md":
        facts = [n.replace("£", "") for n in re.findall(r"£?\d[\d,]*\.?\d*", weekly)]
    else:
        queries = [json.loads(q) for q in re.findall(r"`query_metric (\{.*\})`", text)]
        ask = ["-c", ASK, ROOT / "mcp" / "fintech-data"]
        facts = json.loads(run(ask, data_dir, input=json.dumps(queries)))
        assert queries
    if "data card" in text:
        card = (ROOT / "datasets" / "quillfinch" / "DATA_CARD.md").read_text("utf-8")
        rows = "".join(re.findall(r"^\| \*\*P[67]\*\*.*$", card, re.M))
        facts += re.findall(r"\d[\d,]*\.?\d*", rows)
    # Interview numbers belong to the linked bet memo.
    memo = [15] if "bet memo skill" in text else []
    result = check(prose, facts, allow=memo)
    assert result["ungrounded"] == []


def test_a_wrong_number_would_be_caught():
    assert check("It lost £21,928.", [-20928.1])["ungrounded"] == ["£21,928"]
