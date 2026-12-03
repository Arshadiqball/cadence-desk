#!/usr/bin/env python3
"""One client page. The amount stays blank until it is verified."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RULE = "The client is named in every line. The amount stays blank until it is verified and listed."
MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
BANNED = ("guarantee", "saved", "discount", "revenue")


def fold(text: object) -> str:
    return str(text).casefold().replace("’", "'").replace("`", "'")


def has_word(text: object, word: str) -> bool:
    return re.search(rf"\b{re.escape(fold(word))}\b", fold(text)) is not None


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


def contact_in(text: object) -> str:
    raw = str(text)
    if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw):
        return "email"
    if re.search(r"\+\d", raw):
        return "phone number"
    for run in re.findall(r"\d[\d\s().-]{8,}\d", raw):
        if sum(char.isdigit() for char in run) >= 10:
            return "phone number"
    return ""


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

    client = packet.get("client")
    if not isinstance(client, str) or not client.strip():
        fail("client required")
        client = ""
    if not isinstance(packet.get("month"), str) or not MONTH.fullmatch(str(packet.get("month"))):
        fail("month format")
    ledger = packet.get("ledger")
    if not isinstance(ledger, str) or not ledger.strip() or fold(client) not in fold(ledger):
        fail("client is not in the ledger")
        ledger = ledger if isinstance(ledger, str) else ""

    def lines(field: str) -> list[str]:
        value = packet.get(field)
        if not isinstance(value, list) or not value:
            fail(f"{field} list")
            return []
        kept: list[str] = []
        for line in value:
            if not isinstance(line, str) or fold(line).strip() not in fold(ledger):
                fail(f"{field} is not in the ledger")
                continue
            if fold(client) not in fold(line):
                fail(f"{field} does not name the client")
            leak = contact_in(line)
            if leak:
                fail(f"{leak} in {field}")
            if "$" in line and packet.get("invoice", {}).get("verified") is not True:
                fail("amount stays blank until it is verified")
            for word in BANNED:
                if has_word(line, word) and not has_word(ledger, word):
                    fail("banned phrase on the page")
            kept.append(line)
        return kept

    lines("shipped")
    lines("waiting")

    invoice = packet.get("invoice")
    if not isinstance(invoice, dict):
        fail("invoice required")
        invoice = {}
    hours = invoice.get("hours")
    if not number_in(ledger, hours):
        fail("hours are not in the ledger")
    verified = invoice.get("verified")
    if not isinstance(verified, bool):
        fail("verified must be true or false")
        verified = False
    amount = invoice.get("amount")
    verified_amounts = packet.get("verified_amounts")
    if not isinstance(verified_amounts, list):
        fail("verified_amounts list")
        verified_amounts = []
    if verified:
        if not isinstance(amount, (int, float)) or isinstance(amount, bool):
            fail("verified amount required")
        elif not any(same_amount(amount, item) for item in verified_amounts):
            fail("amount is not in the verified list")
        elif not number_in(ledger, amount):
            fail("amount is not in the ledger")
        for item in verified_amounts:
            if not number_in(ledger, item):
                fail("amount is not in the ledger")
                break
    else:
        if amount is not None:
            fail("amount stays blank until it is verified")
        if verified_amounts:
            fail("verified list must be empty")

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
