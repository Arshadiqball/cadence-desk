#!/usr/bin/env python3
"""Renewals for one month. The amount stays blank until it is verified."""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

RULE = "A renewal is listed when its date falls in the month. The amount stays blank until it is verified."
MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
NONE = "No renewal falls in this month."


def fold(text: object) -> str:
    return str(text).casefold().replace("’", "'").replace("`", "'")


def as_date(value: object) -> date:
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("date must be YYYY-MM-DD") from exc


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


def same_amount(left: object, right: object) -> bool:
    if isinstance(left, bool) or isinstance(right, bool):
        return False
    if not isinstance(left, (int, float)) or not isinstance(right, (int, float)):
        return False
    return float(left) == float(right)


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
        month = ""
    ledger = packet.get("ledger")
    if not isinstance(ledger, str) or not ledger.strip():
        fail("ledger required")
        ledger = ""
    renewals = packet.get("renewals")
    if not isinstance(renewals, list):
        fail("renewals list")
        renewals = []
    verified_amounts = packet.get("verified_amounts")
    if not isinstance(verified_amounts, list):
        fail("verified_amounts list")
        verified_amounts = []

    listed: set[str] = set()
    for row in renewals:
        if not isinstance(row, dict):
            fail("renewals list")
            continue
        client = row.get("client", "")
        line = row.get("line", "")
        if not isinstance(client, str) or not client.strip() or fold(client) not in fold(ledger):
            fail("client is not in the ledger")
        if not isinstance(line, str) or fold(line).strip() not in fold(ledger) or fold(client) not in fold(line):
            fail("renewal line is not in the ledger")
        try:
            current = as_date(row.get("on"))
        except ValueError as exc:
            fail(str(exc))
            current = None
        if current is not None:
            if f"{current.year:04d}-{current.month:02d}" != month:
                fail("renewal is outside the month")
            elif isinstance(line, str) and current.isoformat() not in line:
                fail("renewal date is not in the line")
            else:
                listed.add(current.isoformat())
        verified = row.get("verified")
        amount = row.get("amount")
        if not isinstance(verified, bool):
            fail("verified must be true or false")
            verified = False
        if verified:
            if not isinstance(amount, (int, float)) or isinstance(amount, bool):
                fail("verified amount required")
            elif not any(same_amount(amount, item) for item in verified_amounts):
                fail("amount is not in the verified list")
            elif not number_in(ledger, amount):
                fail("amount is not in the ledger")
        elif amount is not None:
            fail("amount stays blank until it is verified")

    if not renewals and NONE not in ledger:
        fail("empty renewal line is missing")
    any_verified = any(isinstance(row, dict) and row.get("verified") is True for row in renewals)
    if verified_amounts and not any_verified:
        fail("verified list must be empty")

    for token in DATE.findall(ledger):
        try:
            current = as_date(token)
        except ValueError:
            continue
        if f"{current.year:04d}-{current.month:02d}" == month and token not in listed:
            fail("renewal date is still in the ledger")
            break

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
