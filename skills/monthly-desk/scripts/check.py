#!/usr/bin/env python3
"""Month sheet. Lines and hour counts are copied from the ledger."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RULE = "Every line is copied from the ledger. Unbilled hours appear only when an hours file was provided. There are three priorities."
MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
NO_OPEN = "Nothing is still open."
NO_HOURS = "Hours file was not provided."
NONE_UNBILLED = "Nothing is unbilled."


def fold(text: object) -> str:
    return str(text).casefold().replace("’", "'").replace("`", "'")


def number_in(text: object, number: object) -> bool:
    if isinstance(number, bool) or not isinstance(number, (int, float)):
        return False
    if isinstance(number, float) and number.is_integer():
        token = str(int(number))
    elif isinstance(number, int):
        token = str(number)
    else:
        token = str(number)
    return re.search(rf"(?<!\d){re.escape(token)}(?!\d)", str(text)) is not None


def check(packet: dict) -> dict:
    if not isinstance(packet, dict):
        raise ValueError("expected a JSON object")
    violations: list[str] = []

    def fail(message: str) -> None:
        if message not in violations:
            violations.append(message)

    month = packet.get("month")
    if not isinstance(month, str) or not MONTH.fullmatch(month):
        fail("month format")
    if not isinstance(packet.get("hours_file"), bool):
        fail("hours_file must be true or false")
    ledger = packet.get("ledger")
    if not isinstance(ledger, str) or not ledger.strip():
        fail("ledger required")
        ledger = ""
    hours_file = packet.get("hours_file") is True

    shipped = packet.get("shipped")
    if not isinstance(shipped, list) or not shipped:
        fail("shipped list")
        shipped = []
    for line in shipped:
        if not isinstance(line, str) or fold(line).strip() not in fold(ledger):
            fail("shipped is not in the ledger")

    open_lines = packet.get("open")
    if not isinstance(open_lines, list):
        fail("open list")
        open_lines = []
    if not open_lines and NO_OPEN not in ledger:
        fail("open line is missing")
    for line in open_lines:
        if not isinstance(line, str) or fold(line).strip() not in fold(ledger):
            fail("open is not in the ledger")

    unbilled = packet.get("unbilled")
    if not isinstance(unbilled, list):
        fail("unbilled list")
        unbilled = []
    if not hours_file:
        if unbilled:
            fail("unbilled stays empty without an hours file")
        if NO_HOURS not in ledger:
            fail("hours file line is missing")
    elif not unbilled:
        if NONE_UNBILLED not in ledger:
            fail("unbilled line is missing")
    for row in unbilled:
        if not isinstance(row, dict):
            fail("unbilled list")
            continue
        client = row.get("client", "")
        source = row.get("source", "")
        hours = row.get("hours")
        if not isinstance(client, str) or not client.strip() or fold(client) not in fold(ledger):
            fail("client is not in the ledger")
        if not isinstance(source, str) or fold(source).strip() not in fold(ledger) or fold(client) not in fold(source):
            fail("unbilled source is not in the ledger")
        if not number_in(ledger, hours) or not number_in(source, hours):
            fail("hours are not in the ledger")

    priorities = packet.get("priorities")
    if not isinstance(priorities, list) or len(priorities) != 3:
        fail("priorities must be three lines")
        priorities = []
    seen: set[str] = set()
    for line in priorities:
        if not isinstance(line, str) or fold(line).strip() not in fold(ledger):
            fail("priority is not in the ledger")
            continue
        marker = fold(line).strip()
        if marker in seen:
            fail("duplicate priority")
        seen.add(marker)

    return {"pass": not violations, "violations": violations, "rule": RULE}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 2 or argv[0] != "check":
        payload = {"pass": False, "violations": ["usage: check.py check <input.json>"]}
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 2
    path = Path(argv[1])
    try:
        packet = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        payload = {"pass": False, "violations": [f"could not read {path.name}: {exc}"]}
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 2
    if not isinstance(packet, dict):
        payload = {"pass": False, "violations": ["expected a JSON object"]}
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 2
    try:
        result = check(packet)
    except ValueError as exc:
        result = {"pass": False, "violations": [str(exc)]}
        json.dump(result, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 1
    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
