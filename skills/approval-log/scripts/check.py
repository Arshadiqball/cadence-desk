#!/usr/bin/env python3
"""Pending or live. Live only when the notes already say so."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RULE = "Live is allowed only when the copied note says live or post successful. One community appears once."
ID_SHAPE = re.compile(r"^\d{2}$")


def fold(text: object) -> str:
    return str(text).casefold().replace("’", "'").replace("`", "'")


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
    posts = packet.get("posts")
    if not isinstance(posts, list) or not posts:
        fail("posts list")
        posts = []
    seen: set[str] = set()
    for row in posts:
        if not isinstance(row, dict):
            fail("posts list")
            continue
        item_id = row.get("id")
        community = row.get("community", "")
        status = row.get("status")
        note = row.get("note", "")
        if not isinstance(item_id, str) or not ID_SHAPE.fullmatch(item_id):
            fail("id format")
        if not isinstance(community, str) or not community.strip():
            fail("community required")
        else:
            marker = fold(community).strip()
            if marker in seen:
                fail("community already has a proof")
            seen.add(marker)
            if fold(community) not in fold(note):
                fail("community is not in the note")
        if not isinstance(note, str) or fold(note).strip() not in fold(notes):
            fail("note is not in the notes")
            note = ""
        if status == "live":
            if "live" not in fold(note) and "post successful" not in fold(note):
                fail("live note is missing")
        elif status == "pending":
            if "pending" not in fold(note) and "submitted" not in fold(note):
                fail("pending note is missing")
        else:
            fail("status is not an allowed value")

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
