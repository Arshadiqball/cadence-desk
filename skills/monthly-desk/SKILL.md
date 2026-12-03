---
name: monthly-desk
description: "Builds the month sheet from a ledger: what shipped, what is open, unbilled hours only when an hours file was provided, and three priorities copied from the ledger. Use when writing the monthly desk, the month close, or the first working day."
license: MIT
---

# Monthly desk

Every line is copied from the ledger. Unbilled hours appear only when `hours_file` is true, and the hour count is a number already written in the ledger. There are three priorities.

This is for people closing the month. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste the ledger. Say whether the hours file was provided. If it was not, the ledger includes the sentence `Hours file was not provided.` and `unbilled` is empty.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example.

```json
{
  "month": "2026-12",
  "hours_file": true,
  "ledger": "Shipped the Maldives guide. AcadiLock invoice is still open. Unbilled hours for Pin Homes are 12. Priority one is the clinic follow-up. Priority two is the AirBlue connector. Priority three is the month invoice.",
  "shipped": ["Shipped the Maldives guide."],
  "open": ["AcadiLock invoice is still open."],
  "unbilled": [
    {
      "client": "Pin Homes",
      "hours": 12,
      "source": "Unbilled hours for Pin Homes are 12."
    }
  ],
  "priorities": [
    "Priority one is the clinic follow-up.",
    "Priority two is the AirBlue connector.",
    "Priority three is the month invoice."
  ]
}
```

If nothing is open, `open` is `[]` and the ledger contains `Nothing is still open.` If nothing is unbilled and the hours file exists, the ledger contains `Nothing is unbilled.`

After this sheet passes, run `client-one-pager` once for each client named here.

## Check

From this skill directory:

```bash
python scripts/check.py check input.json
```

Read `pass` and `violations`. If `pass` is false, change the draft and run the script again. Do not delete a violation to make it pass.

## Show this, then stop

Show what shipped, what is open, the unbilled lines or the blank, and the three priorities.

Ask: Ship it, or change it?
