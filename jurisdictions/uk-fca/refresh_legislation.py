"""Rebuild legislation.json from legislation.gov.uk's data API, or check it is still current.

    python jurisdictions/uk-fca/refresh_legislation.py          # rewrite legislation.json
    python jurisdictions/uk-fca/refresh_legislation.py --check  # exit 1 if any wording changed

Wording is copied from the XML, never typed. Stdlib plus the curl command. Do NOT point this at
the FCA Handbook: its terms ban automated collection except through its own API (see README).
"""

import datetime
import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

OUT = Path(__file__).with_name("legislation.json")
NS = "{http://www.legislation.gov.uk/namespaces/legislation}"
SITE = "https://www.legislation.gov.uk"
CRAWL_DELAY = 5  # seconds, from the site's robots.txt

SECTIONS = [  # (id prefix, path, subsections to include)
    ("FSMA-2000-s21", "/ukpga/2000/8/section/21", ["1", "2", "2A", "3", "8", "13", "14"]),
    ("FSA-2012-s89", "/ukpga/2012/21/section/89", ["1", "2", "4"]),
    ("DMCCA-2024-s226", "/ukpga/2024/13/section/226", ["1", "2", "3", "5"]),
    ("DMCCA-2024-s227", "/ukpga/2024/13/section/227", ["1", "2", "3", "4"]),
]


def words(node: ET.Element) -> str:
    """Text of a provision, with each numbered paragraph written as '(a) ...'."""
    if node.tag == NS + "Pnumber":
        return f" ({''.join(node.itertext()).strip()}) "
    return (node.text or "") + "".join(words(child) + (child.tail or "") for child in node)


def tidy(text: str) -> str:
    return re.sub(r" ([,;.])", r"\1", " ".join(text.split()))


def parse(xml: bytes, prefix: str, path: str, wanted: list[str], retrieved: str) -> list[dict]:
    root = ET.fromstring(xml)
    group = next(root.iter(NS + "P1group"))
    found = {"".join(p.find(NS + "Pnumber").itertext()).strip(): p for p in group.iter(NS + "P2")}
    act = root.find(".//{http://purl.org/dc/elements/1.1/}title").text
    return [
        {
            "id": f"{prefix}({n})",
            "instrument": act,
            "provision": f"section {path.rsplit('/', 1)[1]}({n})",
            "heading": tidy("".join(group.find(NS + "Title").itertext())),
            "text": tidy("".join(words(c) for c in found[n] if c.tag != NS + "Pnumber")),
            "source_url": SITE + path,
            "version_from": group.get("RestrictStartDate"),
            "retrieved": retrieved,
            "reuse_terms": "Open Government Licence v3.0",
            "attribution": "© Crown and database right. Contains public sector information "
            "licensed under the Open Government Licence v3.0.",
        }
        for n in wanted
    ]


def fetch(path: str) -> bytes:
    cmd = ["curl", "-sSfL", "--max-time", "60", f"{SITE}{path}/data.xml"]
    return subprocess.run(cmd, check=True, capture_output=True).stdout


def main() -> int:
    today = datetime.date.today().isoformat()
    rules = []
    for i, (prefix, path, wanted) in enumerate(SECTIONS):
        if i:
            time.sleep(CRAWL_DELAY)
        rules += parse(fetch(path), prefix, path, wanted, today)
    if "--check" in sys.argv:
        old = {r["id"]: r["text"] for r in json.loads(OUT.read_text("utf-8"))}
        changed = sorted(old.items() ^ {r["id"]: r["text"] for r in rules}.items())
        print("changed: " + ", ".join(sorted({c[0] for c in changed})) if changed else "current")
        return 1 if changed else 0
    OUT.write_text(json.dumps(rules, indent=2, ensure_ascii=False) + "\n", "utf-8")
    print(f"wrote {len(rules)} provisions to {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
