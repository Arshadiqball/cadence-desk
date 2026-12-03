---
name: proof-calendar
description: "Checks a case-study log so one community gets one proof and the same proof is not sent to that community twice. Use when choosing the next case study, the next community, or checking the proof calendar."
license: MIT
---

# Proof calendar

A community holds one proof. The same case study can go to a new community later. It cannot go back to a community already in the log, and two proofs cannot share a community.

This is for people choosing the next proof post. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste the catalog and the log of communities already used. `examples/catalog.json` is the fifteen case-study hooks. Replace the sample log with the communities you have already used.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example.

```json
{
  "catalog": [
    {"id": "01", "market": "Automotive", "hook": "Most car buyers don't say no."},
    {"id": "09", "market": "Travel", "hook": "The Maldives, inside ChatGPT and Claude."}
  ],
  "log": [
    {"id": "01", "community": "North Motors Group", "on": "2026-12-02"}
  ],
  "next": {"id": "09", "community": "Harbour Travel Desk", "on": "2026-12-04"}
}
```

## Check

From this skill directory:

```bash
python scripts/check.py check input.json
```

Read `pass` and `violations`. If `pass` is false, change the draft and run the script again. Do not delete a violation to make it pass.

## Show this, then stop

Show the next case study, the community, and the date. Do not post it.

Ask: Ship it, or change it?
