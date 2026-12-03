#!/usr/bin/env python3
"""Pipeline board. Won and lost must be sentences already in the notes."""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

RULE = "Open deals have an owner and a due date. Won and lost need a sentence copied from the notes."
OPEN = {"proposal", "call", "stalled"}
CLOSED = {"won", "lost"}


def fold(text: object) -> str:
    return str(text).casefold().replace("’", "'").replace("`", "'")


def as_date(value: object) -> date:
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("date must be YYYY-MM-DD") from exc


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
        today = as_date(packet.get("today"))
    except ValueError as exc:
        fail(str(exc))
        today = None
    roster = packet.get("roster")
    if not isinstance(roster, list) or not roster or not all(isinstance(item, str) and item.strip() for item in roster):
        fail("roster required")
        roster = []
    names = {fold(item).strip() for item in roster}

    deals = packet.get("deals")
    if not isinstance(deals, list) or not deals:
        fail("deals list")
        deals = []
    seen: set[str] = set()
    stages: set[str] = set()
    for row in deals:
        if not isinstance(row, dict):
            fail("deals list")
            continue
        name = row.get("name", "")
        stage = row.get("stage")
        if not isinstance(name, str) or not name.strip() or fold(name) not in fold(notes):
            fail("deal name is not in the notes")
        elif fold(name).strip() in seen:
            fail("duplicate deal")
        else:
            seen.add(fold(name).strip())
        if stage not in OPEN and stage not in CLOSED:
            fail("stage is not an allowed value")
            continue
        stages.add(stage)
        if stage in OPEN:
            owner = row.get("owner", "")
            if not isinstance(owner, str) or fold(owner).strip() not in names:
                fail("owner is not on the roster")
            try:
                due = as_date(row.get("due"))
            except ValueError as exc:
                fail(str(exc))
                due = None
            if today is not None and due is not None and due < today:
                fail("due date is before today")
        else:
            proof = row.get("proof", "")
            if not isinstance(proof, str) or fold(proof).strip() not in fold(notes):
                fail("proof is not in the notes")
            elif stage not in fold(proof):
                fail("proof does not match the stage")

    if "was won" in fold(notes) and "won" not in stages:
        fail("won deal is still in the notes")
    if "was lost" in fold(notes) and "lost" not in stages:
        fail("lost deal is still in the notes")
    if "no next step" in fold(notes) and "stalled" not in stages:
        fail("stalled deal is still in the notes")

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
