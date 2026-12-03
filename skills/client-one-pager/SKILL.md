---
name: client-one-pager
description: "Writes one page for one client from a ledger: shipped, waiting, and an invoice line that stays blank unless the amount is verified. Use when writing a client one-pager, a monthly client page, or an invoice note."
license: MIT
---

# Client one-pager

The client is named in every line. Hours are a number already in the ledger. The amount stays null until `verified` is true and that amount is on `verified_amounts`. A phone number or an email stays off the page.

This is for people writing one client's month page. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste the client ledger for one client. Mark an amount verified only after it has come from the invoice file. If it has not, leave `amount` null and `verified_amounts` empty.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example with the amount left blank.

```json
{
  "client": "Pin Homes",
  "month": "2026-12",
  "ledger": "Shipped the listing reply flow for Pin Homes. Waiting on floor plans from Pin Homes. Hours on the file are 12.",
  "shipped": ["Shipped the listing reply flow for Pin Homes."],
  "waiting": ["Waiting on floor plans from Pin Homes."],
  "invoice": {"hours": 12, "amount": null, "verified": false},
  "verified_amounts": []
}
```

## Check

From this skill directory:

```bash
python scripts/check.py check input.json
```

Read `pass` and `violations`. If `pass` is false, change the draft and run the script again. Do not delete a violation to make it pass.

## Show this, then stop

Show what shipped, what you are waiting on, the hours, and the amount or the blank.

Ask: Ship it, or change it?
