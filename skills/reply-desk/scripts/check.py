#!/usr/bin/env python3
"""One reply per enquiry. The reply has to use a word from that enquiry."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RULE = "Each reply uses a word from that enquiry and does not claim the reply was already sent."
STOP = {
    "a", "an", "the", "and", "or", "about", "they", "asked", "sent", "yesterday",
    "there", "with", "from", "that", "this", "have", "been", "enquiry", "reply",
    "into", "your", "their", "still", "today", "just", "only",
}
BANNED = ("replied to everyone", "already replied", "we replied", "guarantee", "revenue")


def fold(text: object) -> str:
    return str(text).casefold().replace("’", "'").replace("`", "'")


def words(text: object) -> list[str]:
    return re.findall(r"[a-z0-9']+", fold(text))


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


def content_words(text: object) -> list[str]:
    found = []
    for word in words(text):
        if word in STOP or len(word) < 4 or word in found:
            continue
        found.append(word)
    return found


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
    replies = packet.get("replies")
    if not isinstance(replies, list):
        fail("replies list")
        replies = []
    if "no reply" in fold(notes) and not replies:
        fail("unanswered enquiry is still in the notes")
    seen: set[str] = set()
    for row in replies:
        if not isinstance(row, dict):
            fail("replies list")
            continue
        who = row.get("who", "")
        enquiry = row.get("enquiry", "")
        reply = row.get("reply", "")
        if not isinstance(who, str) or not who.strip() or fold(who) not in fold(notes):
            fail("who is not in the notes")
        elif fold(who).strip() in seen:
            fail("duplicate reply")
        else:
            seen.add(fold(who).strip())
        if not isinstance(enquiry, str) or fold(enquiry).strip() not in fold(notes):
            fail("enquiry is not in the notes")
            enquiry = ""
        anchors = content_words(enquiry)
        reply_words = set(words(reply))
        if not isinstance(reply, str) or len(words(reply)) < 5:
            fail("reply word count is short")
        elif anchors and not any(word in reply_words for word in anchors):
            fail("reply does not address the enquiry")
        if isinstance(reply, str):
            leak = contact_in(reply)
            if leak:
                fail(f"{leak} in reply")
            if any(phrase in fold(reply) for phrase in BANNED):
                fail("banned phrase in reply")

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
