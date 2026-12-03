---
name: approval-log
description: "Records each proof as pending or live, and live only when the notes say live or post successful. Use when checking approvals, a pending post, or whether a group post is live."
license: MIT
---

# Approval log

A post is pending or live. Live is allowed only when the copied note says live or post successful. One community appears once.

This is for people checking which posts are still waiting. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste the notes that say pending, submitted, live, or post successful. Copy that sentence onto the row.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example.

```json
{
  "notes": "North Motors Group is live. Harbour Travel Desk is pending.",
  "posts": [
    {
      "id": "01",
      "community": "North Motors Group",
      "status": "live",
      "note": "North Motors Group is live."
    },
    {
      "id": "09",
      "community": "Harbour Travel Desk",
      "status": "pending",
      "note": "Harbour Travel Desk is pending."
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

Show each community and whether it is pending or live.

Ask: Ship it, or change it?
