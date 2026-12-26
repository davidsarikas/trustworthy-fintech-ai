#!/usr/bin/env python3
"""Check what an AI feature may do on its own, and apply that policy to one action.

  python autonomy_policy.py check autonomy-policy.yaml
  python autonomy_policy.py decide autonomy-policy.yaml --action refund --amount 40 [--spent 100]
      [--vulnerable]

`check` says NO-GO, NOT READY or READY FOR A DECISION. The bar it applies is this toolkit's own,
not a legal test. `decide` answers allow, ask_customer, ask_staff or block, and blocks whenever
it isn't sure. Developers can import `load`, `check` and `decide`. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date

UNKNOWN = "unknown"
AFFECTS = {
    "information": "tells the customer something",
    "account": "changes an account or its details",
    "money": "moves money",
    "decision": "decides something about a customer: a limit, a freeze, a refusal",
}
WHO = {
    "alone": "the AI, alone",
    "customer_confirms": "the customer confirms",
    "staff_approves": "a member of staff approves",
    "never": "not allowed",
}
KINDS = ("accuracy", "manipulation", "fairness", "handover")
MIN_CASES = 100


# --- Reading the file ---------------------------------------------------------------------------
# A strict subset of YAML: nested keys, lists, text, numbers, true and false. Anything else is an
# error, because a safety file that is half understood is worse than one that is refused.


def scalar(text: str, n: int):
    if text[0] in "\"'":
        if text[0] == '"':
            try:
                return json.loads(text)
            except ValueError:
                pass
        elif re.fullmatch(r"'(?:[^']|'')*'", text):
            return text[1:-1].replace("''", "'")
        raise ValueError(f"line {n}: the quotes don't match.")
    if text in ("true", "false"):
        return text == "true"
    if re.fullmatch(r"-?(0|[1-9]\d*)(\.\d+)?", text):
        return float(text) if "." in text else int(text)
    if text.lower() in ("yes", "no", "on", "off", "null", "~", "true", "false", "y", "n"):
        raise ValueError(f"line {n}: write true, false or {UNKNOWN}, not '{text}'.")
    if text[0] in "[]{}&*!|>%@`?,-" or ": " in text or text[-1] == ":":
        raise ValueError(f"line {n}: put this text in double quotes.")
    if text[0].isdigit() and not re.fullmatch(r"\d{4}-\d\d-\d\d|\d+[ %].*", text):
        raise ValueError(f"line {n}: put '{text}' in double quotes, or write a plain number.")
    return text


def strip_comment(line: str) -> str:
    quote = ""
    for i, c in enumerate(line):
        if quote:
            quote = "" if c == quote else quote
        elif c in "\"'" and (i == 0 or line[i - 1] == " "):
            quote = c
        elif c == "#" and (i == 0 or line[i - 1] == " "):
            return line[:i].rstrip()
    return line.rstrip()


def parse(text: str) -> dict:
    lines = []
    for n, raw in enumerate(text.splitlines(), 1):
        line = strip_comment(raw)
        if "\t" in line:
            raise ValueError(f"line {n}: use spaces, not tabs.")
        if line.strip():
            lines.append((n, len(line) - len(line.lstrip()), line.strip()))

    def block(i: int, indent: int):
        is_list = lines[i][2].startswith("- ")
        out = [] if is_list else {}
        while i < len(lines) and lines[i][1] == indent:
            n, _, body = lines[i]
            if body.startswith("- ") != is_list:
                raise ValueError(f"line {n}: a list and named values are mixed together.")
            if is_list:
                item = body[2:].strip()
                if re.match(r"\w+:(\s|$)", item):  # a list of named values
                    lines[i] = (n, indent + 2, item)
                    value, i = block(i, indent + 2)
                else:
                    value, i = scalar(item, n), i + 1
                out.append(value)
                continue
            m = re.fullmatch(r"(\w+):(?:\s+(.*))?", body)
            if not m:
                raise ValueError(f"line {n}: expected 'name: value'.")
            if m[1] in out:
                raise ValueError(f"line {n}: '{m[1]}' appears twice.")
            i += 1
            if m[2]:
                out[m[1]] = scalar(m[2], n)
            elif i < len(lines) and lines[i][1] > indent:
                out[m[1]], i = block(i, lines[i][1])
            else:
                raise ValueError(f"line {n}: '{m[1]}' is empty. Write {UNKNOWN} if you don't know.")
        if i < len(lines) and lines[i][1] > indent:
            raise ValueError(f"line {lines[i][0]}: the indentation doesn't line up.")
        return out, i

    if not lines:
        raise ValueError("the file is empty.")
    out, i = block(0, lines[0][1])
    if i < len(lines) or not isinstance(out, dict):
        raise ValueError(f"line {lines[min(i, len(lines) - 1)][0]}: the layout doesn't line up.")
    return out


# --- What each value must look like -------------------------------------------------------------


def text_(v):
    return isinstance(v, str) and bool(v.strip())


def flag(v):
    return isinstance(v, bool)


def amount(v):
    return isinstance(v, int | float) and not isinstance(v, bool) and v >= 0


def day(v):
    try:
        return isinstance(v, str) and bool(date.fromisoformat(v))
    except ValueError:
        return False


def one_of(*names):
    test = lambda v: v in names  # noqa: E731
    test.names = names
    return test


TOP = {
    "feature": text_,
    "owner": text_,
    "enabled": flag,
    "review_by": day,
    "currency": text_,
    "anything_not_listed": one_of("block"),
    "log_every_action": flag,
    "customer_told_its_ai": flag,
    "customer_can_reach_a_person": flag,
}
SWITCH = {"who": text_, "last_tested": day}
VULNERABLE = {"hand_to": text_}
ACTION = {
    "name": text_,
    "does": text_,
    "affects": one_of(*AFFECTS),
    "who_decides": one_of(*WHO),
}
MONEY = {"max_each": amount, "max_per_day": amount, "reversible": flag}
DECISION = {"customer_gets_reason": flag, "customer_can_challenge": flag}
TEST = {
    "name": text_,
    "kind": one_of(*KINDS),
    "covers": text_,
    "cases": amount,
    "result": amount,
}


def fields(where: str, got, spec: dict, optional=()) -> tuple[list[str], list[str]]:
    """(problems with the file, values still unknown) for one group of named values."""
    if got == UNKNOWN:
        return [], [f"{where}{k}" for k in spec]
    if not isinstance(got, dict):
        return [f"{where}expected named values."], []
    bad = [f"{where}'{k}' isn't a known name." for k in got if k not in spec and k not in optional]
    unknown = []
    for k, ok in spec.items():
        v = got.get(k, UNKNOWN)
        if v == UNKNOWN:
            unknown.append(f"{where}{k}")
        elif not ok(v):
            names = getattr(ok, "names", None)
            need = f"one of {', '.join(names)}" if names else {
                flag: "true or false", amount: "a number, 0 or more", day: "a date like 2027-03-31"
            }.get(ok, "some text")  # fmt: skip
            bad.append(f"{where}{k} must be {need}.")
    return bad, unknown


def load(path: str) -> dict:
    """Read and validate the file. Raises ValueError if it can't be fully understood."""
    try:
        with open(path, encoding="utf-8") as f:
            p = parse(f.read())
    except (OSError, UnicodeDecodeError) as e:
        raise ValueError(f"can't read that file ({type(e).__name__}).") from None
    validate(p)
    return p


def validate(p: dict) -> list[str]:
    """Raises ValueError listing every mistake. Returns the values still unknown."""
    bad, unknown = fields("", p, TOP, ("kill_switch", "vulnerable_customers", "actions", "tests"))

    def add(result):
        bad.extend(result[0])
        unknown.extend(result[1])

    add(fields("kill_switch: ", p.get("kill_switch", {}), SWITCH))
    vulnerable = p.get("vulnerable_customers", {})
    add(fields("vulnerable_customers: ", vulnerable, VULNERABLE, ("signs",)))
    signs = vulnerable.get("signs", UNKNOWN) if isinstance(vulnerable, dict) else UNKNOWN
    if signs == UNKNOWN:
        unknown.append("vulnerable_customers: signs")
    elif not isinstance(signs, list) or not all(map(text_, signs)):
        bad.append("vulnerable_customers: signs must be a list.")
    actions, tests = p.get("actions"), p.get("tests", UNKNOWN)
    if not isinstance(actions, list) or not all(isinstance(a, dict) for a in actions):
        raise ValueError("actions must be a list with at least one action.")
    names = [a.get("name") for a in actions]
    if len(set(map(str, names))) != len(names):
        bad.append("Two actions have the same name.")
    for a in actions:
        where = f"action {a.get('name', '?')}: "
        if a.get("who_decides") == "never":
            add(fields(where, a, ACTION, (*MONEY, *DECISION)))
            continue
        extra = {"money": MONEY, "decision": DECISION}.get(a.get("affects"), {})
        add(fields(where, a, ACTION | extra, (*MONEY, *DECISION)))
        for k, ok in (MONEY | DECISION).items():
            if k in a and k not in extra and a[k] != UNKNOWN and not ok(a[k]):
                bad.append(f"{where}{k} isn't valid.")
    if tests == UNKNOWN:
        pass  # check() lists each test that's missing
    elif not isinstance(tests, list) or not all(isinstance(t, dict) for t in tests):
        bad.append("tests must be a list, or unknown.")
    else:
        for t in tests:
            where = f"test {t.get('name', '?')}: "
            marks = [k for k in ("at_least", "at_most") if k in t]
            add(fields(where, t, TEST | dict.fromkeys(marks[:1], amount), ("at_least", "at_most")))
            if len(marks) == 2:
                bad.append(f"{where}give at_least or at_most, not both.")
            if not marks:
                unknown.append(f"{where}pass mark (at_least or at_most)")
            if t.get("covers") not in names and t.get("covers") not in (
                "everything",
                UNKNOWN,
                None,
            ):
                bad.append(f"{where}covers must be an action's name, or everything.")
            for k in ("result", *marks):
                if amount(t.get(k)) and t[k] > 1:
                    bad.append(f"{where}{k} is a share from 0 to 1, e.g. 0.98.")
    if bad:
        raise ValueError("\n".join(["fix these first:", *(f"- {b}" for b in bad)]))
    return unknown


# --- The launch bar -----------------------------------------------------------------------------


def passed(t: dict) -> bool | None:
    """None if the result or the pass mark isn't known."""
    mark = t.get("at_least", t.get("at_most", UNKNOWN))
    if UNKNOWN in (mark, t.get("result", UNKNOWN)):
        return None
    return t["result"] >= mark if "at_least" in t else t["result"] <= mark


def check(p: dict, today: date | None = None) -> tuple[list[str], list[str]]:
    """(blockers, values still unknown). An empty pair means it's ready for a person to decide."""
    unknown, stop = validate(p), []
    today = today or date.today()
    if p.get("log_every_action") is False:
        stop.append("Its actions aren't all logged, so mistakes can't be traced or put right.")
    if p.get("customer_told_its_ai") is False:
        stop.append("Customers aren't told they're dealing with an AI.")
    if p.get("customer_can_reach_a_person") is False:
        stop.append("Customers can't reach a person.")
    if day(p.get("review_by")) and date.fromisoformat(p["review_by"]) < today:
        stop.append("The review date has passed.")
    switch = p.get("kill_switch")
    tested = switch.get("last_tested") if isinstance(switch, dict) else None
    if day(tested) and date.fromisoformat(tested) > today:
        stop.append("The off switch hasn't been tested yet: its test date is in the future.")
    live = [a for a in p["actions"] if a.get("who_decides") != "never"]
    for a in live:
        name, alone = a.get("name"), a.get("who_decides") == "alone"
        if a.get("affects") == "money":
            if alone and a.get("reversible") is False:
                stop.append(f"{name}: moves money with nobody checking, and it can't be reversed.")
            each, daily = a.get("max_each"), a.get("max_per_day")
            if amount(each) and amount(daily) and daily < each:
                stop.append(f"{name}: the daily limit is lower than the limit for one payment.")
        if a.get("affects") == "decision":
            if a.get("who_decides") in ("alone", "customer_confirms"):
                stop.append(f"{name}: decides something about a customer with no member of staff.")
            if a.get("customer_gets_reason") is False:
                stop.append(f"{name}: the customer isn't told why.")
            if a.get("customer_can_challenge") is False:
                stop.append(f"{name}: the customer can't ask a person to look again.")
    tests = p.get("tests", UNKNOWN)
    tests = [] if tests == UNKNOWN else tests
    for t in tests:
        if passed(t) is False:
            side = "at least" if "at_least" in t else "at most"
            mark = t.get("at_least", t.get("at_most"))
            stop.append(
                f"Test '{t['name']}' missed its pass mark: {t['result']}, not {side} {mark}."
            )
        if amount(t.get("cases")) and t["cases"] < MIN_CASES:
            stop.append(f"Test '{t['name']}' has {t['cases']} cases. This bar needs {MIN_CASES}.")

    def has(kind, name=None):
        return any(t.get("kind") == kind and t.get("covers") in (name, "everything") for t in tests)

    for a in live:
        if not has("accuracy", a.get("name")):
            unknown.append(f"test: does it get '{a.get('name')}' right?")
        if a.get("affects") in ("money", "account") and not has("manipulation", a.get("name")):
            unknown.append(f"test: can someone trick it into a wrong '{a.get('name')}'?")
        if a.get("affects") == "decision" and not has("fairness", a.get("name")):
            unknown.append(f"test: does '{a.get('name')}' treat groups of customers fairly?")
    if not any(t.get("kind") == "handover" for t in tests):
        unknown.append("test: does it hand vulnerable customers to a person?")
    return stop, unknown


def decide(p: dict, action: str, amount_=None, spent=0, vulnerable=False) -> tuple[str, str]:
    """(allow | ask_customer | ask_staff | block, why). Blocks whenever something isn't known."""
    a = next((a for a in p["actions"] if a.get("name") == action), None)
    if a is None:
        return "block", "This action isn't in the policy."
    who = a.get("who_decides", UNKNOWN)
    if who in ("never", UNKNOWN):
        return "block", "The policy doesn't allow this action."
    if p.get("enabled") is not True:
        return "block", "The feature is switched off."
    stop, unknown = check(p)
    if stop or unknown:
        return "block", "The policy doesn't pass its own check."
    if a["affects"] == "money":
        if not amount(amount_) or not amount(spent) or amount_ == 0:
            return "block", "It needs the amount, and what has been spent today."
        if amount_ > a["max_each"] or round(spent + amount_, 2) > a["max_per_day"]:
            return "block", "It's over the limit."
    if vulnerable and a["affects"] != "information":
        return "ask_staff", f"Possible vulnerable customer: {p['vulnerable_customers']['hand_to']}."
    result = {"alone": "allow", "customer_confirms": "ask_customer"}.get(who, "ask_staff")
    return result, f"Policy: {WHO[who]}."


# --- Command line -------------------------------------------------------------------------------


def report(p: dict) -> str:
    stop, unknown = check(p)
    plural = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")  # noqa: E731
    if stop:
        verdict = f"NO-GO: {plural(len(stop), 'blocker')}"
        verdict += f", and {plural(len(unknown), 'answer')} missing." if unknown else "."
    elif unknown:
        verdict = f"NOT READY: {plural(len(unknown), 'answer')} missing."
    else:
        verdict = "READY FOR A DECISION: nothing blocks it on this bar. A person decides."
    out = [f"VERDICT: {verdict}"]
    out += ["", "Blockers:", *(f"- {s}" for s in stop)] if stop else []
    out += ["", "Still unknown:", *(f"- {u}" for u in unknown)] if unknown else []
    out += [
        "",
        "| action | affects | who decides | limit each | limit per day |",
        "|" + " --- |" * 5,
    ]
    for a in p["actions"]:
        who = WHO.get(a.get("who_decides"), UNKNOWN)
        cells = [a.get("name"), a.get("affects", UNKNOWN), who]
        cells += [str(a.get(k, "-")) for k in ("max_each", "max_per_day")]
        out.append("| " + " | ".join(map(str, cells)) + " |")
    state = {True: "ON", False: "OFF"}.get(p.get("enabled"), UNKNOWN)
    out += ["", f"The policy is switched {state}. Anything not listed is blocked."]
    if stop or unknown:
        fix = "fix the blockers" if stop else "get the missing answers"
        out.append(
            f"The owner's choices now: {fix} and check again, cut the feature down and check "
            "again, or stop. Launching isn't one of them."
        )
    else:
        out.append("The owner's choices now: launch as described, or hold.")
    out.append("This bar is the toolkit's own. Passing it doesn't mean the feature is compliant.")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").add_argument("file")
    d = sub.add_parser("decide")
    d.add_argument("file")
    d.add_argument("--action", required=True)
    d.add_argument("--amount", type=float)
    d.add_argument("--spent", type=float, default=0, help="already moved today for this customer")
    d.add_argument("--vulnerable", action="store_true")
    a = ap.parse_args()
    try:
        p = load(a.file)
        if a.cmd == "check":
            print(report(p))
        else:
            print(": ".join(decide(p, a.action, a.amount, a.spent, a.vulnerable)))
    except ValueError as e:
        sys.exit(
            f"block: this policy can't be used: {e}"
            if a.cmd == "decide"
            else f"Can't check it: {e}"
        )


if __name__ == "__main__":
    main()
