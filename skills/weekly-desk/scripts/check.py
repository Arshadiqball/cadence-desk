#!/usr/bin/env python3
"""Friday sheet. One proof, and only for a community that is still unused."""
from __future__ import annotations

import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

RULE = "The week starts Monday. The proof goes to one community that is not already used."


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


def has_name(text: object, name: object) -> bool:
    cleaned = fold(name).strip()
    if not cleaned:
        return False
    return re.search(rf"\b{re.escape(cleaned)}\b", fold(text)) is not None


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
        start = as_date(packet.get("week_of"))
    except ValueError as exc:
        fail(str(exc))
        start = None
    else:
        if start.weekday() != 0:
            fail("week_of must be a Monday")
    end = start + timedelta(days=6) if start else None

    roster = packet.get("roster")
    if not isinstance(roster, list) or not roster or not all(isinstance(item, str) and item.strip() for item in roster):
        fail("roster required")
        roster = []

    def in_week(value: object, label: str) -> None:
        try:
            current = as_date(value)
        except ValueError as exc:
            fail(str(exc))
            return
        if start is not None and end is not None and not start <= current <= end:
            fail(label)

    proposals = packet.get("proposals")
    if not isinstance(proposals, list):
        fail("proposals list")
        proposals = []
    if "proposal sent" in fold(notes) and not proposals:
        fail("proposal is still in the notes")
    for row in proposals:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str) or fold(row.get("name")) not in fold(notes):
            fail("proposal name is not in the notes")
            continue
        in_week(row.get("sent"), "sent date is outside the week")

    calls = packet.get("calls_held")
    if not isinstance(calls, list):
        fail("calls_held list")
        calls = []
    if "call held" in fold(notes) and not calls:
        fail("call is still in the notes")
    for row in calls:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str) or fold(row.get("name")) not in fold(notes):
            fail("call name is not in the notes")
            continue
        in_week(row.get("on"), "call date is outside the week")

    stalled = packet.get("stalled")
    if not isinstance(stalled, list):
        fail("stalled list")
        stalled = []
    if "no next step" in fold(notes) and not stalled:
        fail("stalled work is still in the notes")
    for row in stalled:
        if not isinstance(row, dict):
            fail("stalled list")
            continue
        name = row.get("name", "")
        owner = row.get("owner", "")
        nxt = row.get("next", "")
        if not isinstance(name, str) or fold(name) not in fold(notes):
            fail("stalled name is not in the notes")
        if not isinstance(owner, str) or not has_name(" ".join(roster), owner):
            fail("owner is not on the roster")
        if not isinstance(nxt, str) or len(words(nxt)) < 3 or not has_name(nxt, owner):
            fail("next step must name the owner")
        try:
            due = as_date(row.get("due"))
        except ValueError as exc:
            fail(str(exc))
            due = None
        if start is not None and due is not None and due < start:
            fail("due date is before the week")

    studies = packet.get("case_studies")
    if not isinstance(studies, list) or not studies or not all(isinstance(item, str) and item.strip() for item in studies):
        fail("case_studies list")
        studies = []
    used = packet.get("communities_used")
    if not isinstance(used, list) or not all(isinstance(item, str) and item.strip() for item in used):
        fail("communities_used list")
        used = []
    proof = packet.get("proof")
    if not isinstance(proof, dict):
        fail("proof required")
        proof = {}
    study = proof.get("case_study", "")
    community = proof.get("community", "")
    labels = {fold(item).strip() for item in studies}
    if not isinstance(study, str) or fold(study).strip() not in labels or fold(study).strip() not in fold(notes):
        fail("case study is not in the notes")
    used_names = {fold(item).strip() for item in used}
    if not isinstance(community, str) or not community.strip() or fold(community).strip() not in fold(notes):
        fail("community is not in the notes")
    elif fold(community).strip() in used_names:
        fail("community already has a proof")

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
