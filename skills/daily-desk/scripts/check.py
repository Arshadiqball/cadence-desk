#!/usr/bin/env python3
"""Morning sheet. Names and copied lines must already be in the notes."""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

RULE = "Every name and every copied line comes from the notes. The follow-up owner is on the roster. The due date is on or after today."
QUIET = "No unanswered enquiry is in the notes."
BANNED = ("replied to everyone", "all leads", "revenue", "guarantee")
TIME = re.compile(r"(?<!\d)(?:[01]\d|2[0-3]):[0-5]\d")


def fold(text: object) -> str:
    return str(text).casefold().replace("’", "'").replace("`", "'")


def as_date(value: object) -> date:
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("date must be YYYY-MM-DD") from exc


def words(text: object) -> list[str]:
    return re.findall(r"[A-Za-z0-9']+", str(text))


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


def numerals_outside(text: object, source: object) -> bool:
    allowed = set(re.findall(r"\d+(?:\.\d+)?", str(source)))
    return any(number not in allowed for number in re.findall(r"\d+(?:\.\d+)?", str(text)))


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
    roster_names = {fold(item).strip() for item in roster}

    unanswered = packet.get("unanswered")
    if not isinstance(unanswered, list):
        fail("unanswered list")
        unanswered = []
    if "no reply" in fold(notes) and not unanswered:
        fail("unanswered enquiry is still in the notes")
    quiet = packet.get("quiet")
    if unanswered and quiet not in (None, ""):
        fail("quiet is only for an empty list")
    if not unanswered:
        if quiet != QUIET:
            fail("quiet line")
    for row in unanswered:
        if not isinstance(row, dict):
            fail("unanswered list")
            continue
        who = row.get("who", "")
        note = row.get("note", "")
        if not isinstance(who, str) or not who.strip() or fold(who) not in fold(notes):
            fail("who is not in the notes")
        if not isinstance(note, str) or fold(note).strip() not in fold(notes):
            fail("note is not in the notes")
        try:
            arrived = as_date(row.get("arrived"))
        except ValueError as exc:
            fail(str(exc))
            arrived = None
        if today is not None and arrived is not None and arrived > today:
            fail("arrived date is after today")
        leak = contact_in(note) or contact_in(who)
        if leak:
            fail(f"{leak} in unanswered")

    calls = packet.get("calls")
    if not isinstance(calls, list):
        fail("calls list")
        calls = []
    noted_times = set(TIME.findall(notes))
    call_times: set[str] = set()
    for row in calls:
        if not isinstance(row, dict):
            fail("calls list")
            continue
        who = row.get("who", "")
        at = row.get("at", "")
        if not isinstance(who, str) or not who.strip() or fold(who) not in fold(notes):
            fail("who is not in the notes")
        if not isinstance(at, str) or not TIME.fullmatch(at.strip()):
            fail("call time format")
        else:
            call_times.add(at.strip())
            if at.strip() not in noted_times:
                fail("call time is not in the notes")
    if noted_times - call_times:
        fail("call time is still in the notes")

    deliverable = packet.get("deliverable")
    if not isinstance(deliverable, dict):
        fail("deliverable required")
        deliverable = {}
    client = deliverable.get("client", "")
    item = deliverable.get("item", "")
    if not isinstance(client, str) or not client.strip() or fold(client) not in fold(notes):
        fail("client is not in the notes")
    if not isinstance(item, str) or fold(item).strip() not in fold(notes):
        fail("item is not in the notes")
    leak = contact_in(item)
    if leak:
        fail(f"{leak} in deliverable")

    follow = packet.get("follow_up")
    if not isinstance(follow, dict):
        fail("follow_up required")
        follow = {}
    owner = follow.get("owner", "")
    action = follow.get("action", "")
    if not isinstance(owner, str) or fold(owner).strip() not in roster_names:
        fail("owner is not on the roster")
    if not isinstance(action, str) or len(words(action)) < 3:
        fail("action word count is short")
    if isinstance(action, str) and numerals_outside(action, notes):
        fail("number in action is not in the notes")
    try:
        due = as_date(follow.get("due"))
    except ValueError as exc:
        fail(str(exc))
        due = None
    if today is not None and due is not None and due < today:
        fail("due date is before today")
    leak = contact_in(action)
    if leak:
        fail(f"{leak} in follow_up")

    sheet = " ".join(
        [
            str(quiet or ""),
            str(item),
            str(action),
            " ".join(str(row.get("note", "")) for row in unanswered if isinstance(row, dict)),
        ]
    )
    for phrase in BANNED:
        if phrase in fold(sheet):
            fail("banned phrase in the sheet")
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
