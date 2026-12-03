---
name: daily-desk
description: "Builds the morning sheet from notes already in hand: unanswered enquiries, calls, one deliverable, and one follow-up with an owner and a date. Use when writing the daily desk, the morning sheet, or today's follow-ups."
license: MIT
---

# Daily desk

Every name and every copied line comes from the notes. The follow-up owner is on the roster. The due date is on or after today. A phone number or an email stays out of the sheet.

This is for people opening the morning desk. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste today's notes, the roster, and today's date. Copy sentences. Do not add an enquiry, a call, or a client that the notes do not name.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example.

```json
{
  "date": "2026-12-03",
  "notes": "Harbour Clinic sent an enquiry yesterday and there is no reply. Pin Homes call at 11:00. Invoice draft for AcadiLock is due today.",
  "unanswered": [
    {
      "who": "Harbour Clinic",
      "arrived": "2026-12-02",
      "note": "Harbour Clinic sent an enquiry yesterday and there is no reply."
    }
  ],
  "calls": [
    {
      "who": "Pin Homes",
      "at": "11:00"
    }
  ],
  "deliverable": {
    "client": "AcadiLock",
    "item": "Invoice draft for AcadiLock is due today."
  },
  "follow_up": {
    "owner": "Sam",
    "action": "Reply to Harbour Clinic today",
    "due": "2026-12-03"
  },
  "roster": ["Sam"]
}
```

If the notes contain no unanswered enquiry, `unanswered` is `[]` and `quiet` is `No unanswered enquiry is in the notes.` If the notes contain a clock time, the calls list has that time.

## Check

From this skill directory:

```bash
python scripts/check.py check input.json
```

Read `pass` and `violations`. If `pass` is false, change the draft and run the script again. Do not delete a violation to make it pass.

## Show this, then stop

Show the unanswered line, the call, the deliverable, and the follow-up with its owner and due date.

Ask: Ship it, or change it?
