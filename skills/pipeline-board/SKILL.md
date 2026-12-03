---
name: pipeline-board
description: "Boards each deal as proposal, call, stalled, won, or lost. Won and lost need a sentence copied from the notes. Use when writing the pipeline, the Friday board, or open deals."
license: MIT
---

# Pipeline board

Every deal name comes from the notes. An open deal has an owner and a due date on or after today. Won and lost need the sentence that says so.

This is for people reviewing the pipeline. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste the notes, the roster, and today's date. Copy the won or lost sentence. Do not mark a deal won unless the notes say it.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example.

```json
{
  "today": "2026-12-04",
  "notes": "Proposal sent to DAMAC. Call held with AirBlue. MakeShopify has no next step. Pin Homes was won on 2026-12-01.",
  "roster": ["Sam"],
  "deals": [
    {"name": "DAMAC", "stage": "proposal", "owner": "Sam", "due": "2026-12-07"},
    {"name": "AirBlue", "stage": "call", "owner": "Sam", "due": "2026-12-07"},
    {"name": "MakeShopify", "stage": "stalled", "owner": "Sam", "due": "2026-12-07"},
    {"name": "Pin Homes", "stage": "won", "proof": "Pin Homes was won on 2026-12-01."}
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

Show each deal, its stage, and either the owner and date or the proof sentence.

Ask: Ship it, or change it?
