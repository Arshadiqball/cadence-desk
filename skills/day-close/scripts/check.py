#!/usr/bin/env python3
"""Evening sheet. Finished lines come from the notes. Carry-over is dated after today."""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

RULE = "Finished lines are copied from the notes. Carry-over has an owner on the roster and a date after today."


def fold(text: object) -> str:
    return str(text).casefold().replace("’", "'").replace("`", "'")


def as_date(value: object) -> date:
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("date must be YYYY-MM-DD") from exc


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


def check(packet: dict) -> dict:
    if not isinstance(packet, dict):
        raise ValueError("expected a JSON object")
    violations: list[str] = []

    def fail(message: str) -> None:
        if message not in violations:
            violations.append(message)

    notes = packet.get("notes")
    if not isinstance(notes, str) or not notes.strip():
        fail("notes required")
        notes = ""
    try:
        today = as_date(packet.get("date"))
    except ValueError as exc:
        fail(str(exc))
        today = None
    roster = packet.get("roster")
    if not isinstance(roster, list) or not roster or not all(isinstance(item, str) and item.strip() for item in roster):
        fail("roster required")
        roster = []
    names = {fold(item).strip() for item in roster}

    done = packet.get("done")
    if not isinstance(done, list) or not done:
        fail("done list")
        done = []
    done_marks: set[str] = set()
    for line in done:
        if not isinstance(line, str) or fold(line).strip() not in fold(notes):
            fail("done is not in the notes")
            continue
        done_marks.add(fold(line).strip())
        leak = contact_in(line)
        if leak:
            fail(f"{leak} in done")

    carry = packet.get("carry")
    if not isinstance(carry, list):
        fail("carry list")
        carry = []
    if "still needs" in fold(notes) and not carry:
        fail("carry-over is still in the notes")
    for row in carry:
        if not isinstance(row, dict):
            fail("carry list")
            continue
        item = row.get("item", "")
        owner = row.get("owner", "")
        if not isinstance(item, str) or fold(item).strip() not in fold(notes):
            fail("carry item is not in the notes")
        elif fold(item).strip() in done_marks:
            fail("carry item is already done")
        if not isinstance(owner, str) or fold(owner).strip() not in names:
            fail("owner is not on the roster")
        try:
            due = as_date(row.get("due"))
        except ValueError as exc:
            fail(str(exc))
            due = None
        if today is not None and due is not None and due <= today:
            fail("due date is not after today")
        if isinstance(item, str) and contact_in(item):
            fail(f"{contact_in(item)} in carry")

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
