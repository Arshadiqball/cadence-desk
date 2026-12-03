---
name: weekly-desk
description: "Builds the Friday sheet from notes: proposals sent, calls held, stalled work with an owner, and one case study for a community that has not been used. Use when writing the weekly desk, the Friday review, or this week's proof post."
license: MIT
---

# Weekly desk

The week starts Monday. Names come from the notes. The proof goes to one community that is not already in `communities_used`. Copy that list from the proof calendar before you draft.

This is for people opening the Friday desk. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste the week notes, the roster, the case-study labels, and the communities already used. The week date is the Monday.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example.

```json
{
  "week_of": "2026-11-30",
  "notes": "Proposal sent to DAMAC on 2026-12-01. Call held with AirBlue on 2026-12-02. MakeShopify has no next step. Post The Maldives proof to AI Innovators Network.",
  "roster": ["Sam"],
  "proposals": [
    {"name": "DAMAC", "sent": "2026-12-01"}
  ],
  "calls_held": [
    {"name": "AirBlue", "on": "2026-12-02"}
  ],
  "stalled": [
    {
      "name": "MakeShopify",
      "next": "Sam asks MakeShopify for a next step",
      "owner": "Sam",
      "due": "2026-12-07"
    }
  ],
  "proof": {
    "case_study": "The Maldives proof",
    "community": "AI Innovators Network"
  },
  "communities_used": ["North Motors Group"],
  "case_studies": ["The Maldives proof", "Missed calls are missed patients"]
}
```

## Check

From this skill directory:

```bash
python scripts/check.py check input.json
```

Read `pass` and `violations`. If `pass` is false, change the draft and run the script again. Do not delete a violation to make it pass.

## Show this, then stop

Show the proposals, the calls, the stalled owner, and the one proof with its community.

Ask: Ship it, or change it?
