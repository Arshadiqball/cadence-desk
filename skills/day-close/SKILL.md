---
name: day-close
description: "Closes the day from the notes: lines that were finished, and carry-over with an owner and a later date. Use when writing the day close, the evening sheet, or what is still open tonight."
license: MIT
---

# Day close

Finished lines are copied from the notes. Anything still open has an owner on the roster and a date after today.

This is for people closing the day. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste today's notes, the roster, and today's date.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example.

```json
{
  "date": "2026-12-03",
  "notes": "Replied to Harbour Clinic about missed calls. Pin Homes call at 11:00 still needs a note.",
  "roster": ["Sam"],
  "done": ["Replied to Harbour Clinic about missed calls."],
  "carry": [
    {
      "item": "Pin Homes call at 11:00 still needs a note.",
      "owner": "Sam",
      "due": "2026-12-04"
    }
  ]
}
```

## Check

From this skill directory:

```bash
python scripts/check.py check input.json
```

Read `pass` and `violations`. If `pass` is false, change the draft and run the script again. Do not delete a violation to make it pass.

## Show this, then stop

Show what was finished, and each carry-over with its owner and date.

Ask: Ship it, or change it?
