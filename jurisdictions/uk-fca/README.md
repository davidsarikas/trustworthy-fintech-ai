# UK financial promotions rule pack

> The exact wording of UK rules on financial promotions, for tools and people that need to quote them correctly.

**Module:** jurisdictions · **Status:** see [STATUS.md](../../STATUS.md) · **Needs:** nothing to read it; Python 3.11+ and curl to refresh it

## Why it exists

An AI that reviews marketing copy can misquote a rule, or invent one. This pack gives it a fixed text to quote from. Each entry records where the wording came from, which version it is and when it was copied.

## Who it's for

- Developers building a reviewer that has to cite its rules
- Product managers and marketers who want to read the law behind a "no"

## What's in it

[`legislation.json`](legislation.json) holds 18 subsections from four sections of UK law:

| Section | About |
|---|---|
| Financial Services and Markets Act 2000, s. 21 | Who may communicate or approve a financial promotion |
| Financial Services Act 2012, s. 89 | The offence of making misleading statements |
| Digital Markets, Competition and Consumers Act 2024, s. 226 | Misleading actions, including true information presented misleadingly |
| Digital Markets, Competition and Consumers Act 2024, s. 227 | Misleading omissions, including information that is unclear or easy to miss |

**Not in it yet: any FCA Handbook rule.** The detailed rules on fair wording, risk warnings and past performance are in the Handbook, so this pack can't support a full promotion review yet.

## Quickstart

From the repo root:

```bash
python -c "import json; print(next(r['text'] for r in json.load(open('jurisdictions/uk-fca/legislation.json', encoding='utf-8')) if r['id'] == 'DMCCA-2024-s226(2)'))"
```

```text
In subsection (1)(a), the reference to misleading information includes a reference to information which, although true, is presented in a misleading way.
```

To see whether the law has changed since the pack was built:

```bash
python jurisdictions/uk-fca/refresh_legislation.py --check
```

It prints `current`, or the IDs whose wording changed.

## Fields

| Field | Meaning |
|---|---|
| `id` | The ID to cite, such as `FSMA-2000-s21(1)` |
| `instrument`, `provision`, `heading` | Where the wording sits |
| `text` | The wording. Line breaks and spacing are simplified, and legislation.gov.uk's amendment brackets and footnotes are left out. |
| `source_url` | The official page |
| `version_from` | The date this version of the section starts, as given by the source |
| `retrieved` | The date it was copied |
| `reuse_terms`, `attribution` | The licence, and the credit to keep with the text |

## Sources and reuse terms (reviewed 25 Dec 2026)

| Source | May we republish it? | May we collect it automatically? |
|---|---|---|
| [legislation.gov.uk](https://www.legislation.gov.uk/developer) | Yes, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/), except where otherwise stated | Yes, through its data API. `robots.txt` asks for 5 seconds between requests, and the script waits that long. |
| [FCA Handbook](https://handbook.fca.org.uk/footer-widget/terms-and-conditions) | Yes, under the same licence, crediting the FCA (clauses 25 and 26) | **Only through the FCA's own API**, which needs a registered token. Clause 35.3 bans scrapers, bots and other automated tools on the website. |

The excerpts stay under the Open Government Licence. This repo's own licences don't apply to them.

This is a reading of the published terms, not legal advice. The pack isn't affiliated with or endorsed by the FCA.

## Evaluation

- **Acceptance criterion** (from [docs/strategy.md §6](../../docs/strategy.md#6-the-initial-15-resources), R11): "every excerpt records its source URL, retrieval date and reuse terms, checked before inclusion".
- **How to run the tests:** `pytest jurisdictions`
- **Last result:** see STATUS.md

## Limitations

- **It's a selection, not the full law.** Exemptions, definitions and secondary legislation are missing, including the Financial Promotion Order.
- **An entry being here doesn't mean it applies to your promotion.** That's a question for a qualified person.
- **It can go out of date.** The tests are offline and don't check for changes in the law; run `--check` before relying on it.
- The official source is the authority. If the wording here differs, the source is right.

*Educational resource. Not financial, legal or compliance advice.*
