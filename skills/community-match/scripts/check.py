#!/usr/bin/env python3
"""A proof can enter only a community that admits its market."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RULE = "The next proof can go only to a community whose admit list includes that market."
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

    catalog = packet.get("catalog")
    if not isinstance(catalog, list) or not catalog:
        fail("catalog list")
        catalog = []
    markets: dict[str, str] = {}
    for row in catalog:
        if not isinstance(row, dict):
            fail("catalog list")
            continue
        item_id = row.get("id")
        market = row.get("market")
        if not isinstance(item_id, str) or not ID_SHAPE.fullmatch(item_id):
            fail("id format")
            continue
        if item_id in markets:
            fail("duplicate id")
        if not isinstance(market, str) or not market.strip():
            fail("market required")
            continue
        markets[item_id] = market.strip()

    communities = packet.get("communities")
    if not isinstance(communities, list) or not communities:
        fail("communities list")
        communities = []
    admits: dict[str, set[str]] = {}
    for row in communities:
        if not isinstance(row, dict):
            fail("communities list")
            continue
        name = row.get("name")
        allowed = row.get("admits")
        if not isinstance(name, str) or not name.strip():
            fail("community required")
            continue
        marker = fold(name).strip()
        if marker in admits:
            fail("duplicate community")
        if not isinstance(allowed, list) or not allowed or not all(isinstance(item, str) and item.strip() for item in allowed):
            fail("admits list")
            allowed = []
        admits[marker] = {fold(item).strip() for item in allowed}

    nxt = packet.get("next")
    if not isinstance(nxt, dict):
        fail("next required")
        nxt = {}
    item_id = nxt.get("id")
    community = nxt.get("community")
    if not isinstance(item_id, str) or item_id not in markets:
        fail("next id is not in the catalog")
        market = ""
    else:
        market = markets[item_id]
    if not isinstance(community, str) or fold(community).strip() not in admits:
        fail("community is not on the list")
    elif market and fold(market) not in admits[fold(community).strip()]:
        fail("community does not admit that market")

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
