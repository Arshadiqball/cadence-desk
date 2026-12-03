#!/usr/bin/env python3
"""One community, one proof. The same pair cannot be posted twice."""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

RULE = "A community holds one proof. The same case study can go to a new community. It cannot return to a community already in the log."
ID_SHAPE = re.compile(r"^\d{2}$")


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

    catalog = packet.get("catalog")
    if not isinstance(catalog, list) or not catalog:
        fail("catalog list")
        catalog = []
    ids: list[str] = []
    for row in catalog:
        if not isinstance(row, dict):
            fail("catalog list")
            continue
        item_id = row.get("id")
        if not isinstance(item_id, str) or not ID_SHAPE.fullmatch(item_id):
            fail("id format")
            continue
        if item_id in ids:
            fail("duplicate id")
        ids.append(item_id)
        if not isinstance(row.get("market"), str) or not row.get("market", "").strip():
            fail("market required")
        if not isinstance(row.get("hook"), str) or not row.get("hook", "").strip():
            fail("hook required")

    log = packet.get("log")
    if not isinstance(log, list):
        fail("log list")
        log = []
    seen_pairs: set[tuple[str, str]] = set()
    seen_communities: set[str] = set()
    log_dates: list[date] = []
    for row in log:
        if not isinstance(row, dict):
            fail("log list")
            continue
        item_id = row.get("id")
        community = row.get("community")
        if not isinstance(item_id, str) or item_id not in ids:
            fail("id is not in the catalog")
            item_id = ""
        if not isinstance(community, str) or not community.strip():
            fail("community required")
            community = ""
        marker = fold(community).strip()
        pair = (item_id, marker)
        if item_id and marker and pair in seen_pairs:
            fail("that proof was already sent to that community")
        if marker and marker in seen_communities:
            fail("community already has a proof")
        if item_id and marker:
            seen_pairs.add(pair)
            seen_communities.add(marker)
        try:
            log_dates.append(as_date(row.get("on")))
        except ValueError as exc:
            fail(str(exc))

    nxt = packet.get("next")
    if not isinstance(nxt, dict):
        fail("next required")
        nxt = {}
    next_id = nxt.get("id")
    community = nxt.get("community")
    if not isinstance(next_id, str) or next_id not in ids:
        fail("next id is not in the catalog")
        next_id = ""
    if not isinstance(community, str) or not community.strip():
        fail("community required")
        community = ""
    marker = fold(community).strip()
    if next_id and marker and (next_id, marker) in seen_pairs:
        fail("that proof was already sent to that community")
    if marker and marker in seen_communities:
        fail("community already has a proof")
    try:
        posted = as_date(nxt.get("on"))
    except ValueError as exc:
        fail(str(exc))
        posted = None
    if posted is not None and log_dates and posted < max(log_dates):
        fail("date order")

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
