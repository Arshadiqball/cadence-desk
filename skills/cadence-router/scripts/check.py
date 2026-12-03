#!/usr/bin/env python3
"""Name the desk for a date. Do not draft the sheet."""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

RULE = (
    "Monday to Thursday opens the daily desk and the reply desk. Friday opens the weekly desk, "
    "the proof calendar, the community match, the pipeline, and the approval log. "
    "The first working day of the month opens the monthly desk, the client page, and the renewal roll. "
    "Close adds the day-close desk."
)

READS = {
    "daily-desk": ["today's notes"],
    "weekly-desk": ["week notes", "proof log"],
    "monthly-desk": ["ledger", "hours file"],
}
ALSO = {
    "daily-desk": ["reply-desk"],
    "weekly-desk": ["proof-calendar", "community-match", "pipeline-board", "approval-log"],
    "monthly-desk": ["client-one-pager", "renewal-roll"],
}


def as_date(value: object) -> date:
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("date must be YYYY-MM-DD") from exc


def first_working_day(year: int, month: int) -> date:
    cursor = date(year, month, 1)
    while cursor.weekday() >= 5:
        cursor += timedelta(days=1)
    return cursor


def check(packet: dict) -> dict:
    if not isinstance(packet, dict):
        raise ValueError("expected a JSON object")
    violations: list[str] = []

    def fail(message: str) -> None:
        if message not in violations:
            violations.append(message)

    today = None
    try:
        today = as_date(packet.get("date"))
    except ValueError as exc:
        fail(str(exc))
    if packet.get("weekday_start") != "monday":
        fail("weekday_start must be monday")
    if packet.get("month_close") != "first-working-day":
        fail("month_close must be first-working-day")
    part = packet.get("part", "morning")
    if part not in ("morning", "close"):
        fail("part must be morning or close")

    desk = None
    also: list[str] = []
    reads: list[str] = []
    reason = ""
    weekday = None
    if today is not None:
        weekday = today.strftime("%A")
        if today == first_working_day(today.year, today.month):
            desk = "monthly-desk"
            reason = "First working day of the month."
        elif today.weekday() == 4:
            desk = "weekly-desk"
            reason = "Friday is the weekly desk."
        elif today.weekday() >= 5:
            desk = "daily-desk"
            reason = "Saturday and Sunday stay on the daily desk."
        else:
            desk = "daily-desk"
            reason = "A working day before Friday is the daily desk."
        also = list(ALSO[desk])
        reads = list(READS[desk])
        if part == "close":
            also.append("day-close")
            reads.append("day notes")
    return {
        "pass": not violations,
        "desk": desk,
        "also": also,
        "weekday": weekday,
        "reason": reason,
        "reads": reads,
        "violations": violations,
        "rule": RULE,
    }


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
