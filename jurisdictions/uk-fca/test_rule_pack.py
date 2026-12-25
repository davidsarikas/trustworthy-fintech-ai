"""Offline checks on every rule pack file: complete provenance, unique IDs, clean wording."""

import datetime
import json
from pathlib import Path

import refresh_legislation as rl

HERE = Path(__file__).parent
RULES = [r for f in sorted(HERE.glob("*.json")) for r in json.loads(f.read_text("utf-8"))]
FIELDS = set("id instrument provision heading text source_url version_from retrieved".split()) | {
    "reuse_terms",
    "attribution",
}


def test_every_rule_has_full_provenance():
    assert RULES
    for r in RULES:
        assert set(r) == FIELDS and all(r.values()), r.get("id")
        assert r["source_url"].startswith(
            ("https://www.legislation.gov.uk/", "https://handbook.fca.org.uk/")
        ), r["id"]
        assert datetime.date.fromisoformat(r["version_from"]) <= datetime.date.fromisoformat(
            r["retrieved"]
        ), r["id"]


def test_ids_are_unique_and_text_is_tidy():
    assert len({r["id"] for r in RULES}) == len(RULES)
    for r in RULES:
        assert r["text"] == " ".join(r["text"].split()), r["id"]


def test_parser_keeps_words_and_numbers_paragraphs():
    xml = b"""<L xmlns="http://www.legislation.gov.uk/namespaces/legislation"
      xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Test Act</dc:title>
      <P1group RestrictStartDate="2020-01-01"><Title>Heading</Title><P1><P1para>
      <P2><Pnumber>1</Pnumber><P2para><Text>A person must not\xe2\x80\x94</Text>
      <P3><Pnumber>a</Pnumber><P3para><Text>do <Addition>this</Addition> , or</Text></P3para></P3>
      <P3><Pnumber>b</Pnumber><P3para><Text>that.</Text></P3para></P3></P2para></P2>
      <P2><Pnumber>2</Pnumber><P2para><Text>Not wanted.</Text></P2para></P2>
      </P1para></P1></P1group></L>"""
    (rule,) = rl.parse(xml, "T", "/ukpga/2020/1/section/9", ["1"], "2020-02-02")
    assert rule["text"] == "A person must not— (a) do this, or (b) that."
    assert (rule["id"], rule["provision"]) == ("T(1)", "section 9(1)")
