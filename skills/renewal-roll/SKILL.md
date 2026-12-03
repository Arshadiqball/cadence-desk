---
name: renewal-roll
description: "Lists the renewals that fall in the month, with the amount left blank until it is verified. Use when writing the renewal roll, the month's renewals, or which clients renew."
license: MIT
---

# Renewal roll

A renewal is listed only when its date falls in the month and the line is copied from the ledger. The amount stays blank until it is verified.

This is for people opening the month. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste the ledger. Copy each renewal line whose date is in this month. Leave the amount null until the invoice file verifies it.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example.

```json
{
  "month": "2026-12",
  "ledger": "Pin Homes renews on 2026-12-15. AcadiLock renews on 2027-01-04.",
  "renewals": [
    {
      "client": "Pin Homes",
      "on": "2026-12-15",
      "line": "Pin Homes renews on 2026-12-15.",
      "amount": null,
      "verified": false
    }
  ],
  "verified_amounts": []
}
```

If no date in the ledger falls in the month, `renewals` is `[]` and the ledger contains `No renewal falls in this month.`

## Check

From this skill directory:

```bash
python scripts/check.py check input.json
```

Read `pass` and `violations`. If `pass` is false, change the draft and run the script again. Do not delete a violation to make it pass.

## Show this, then stop

Show each client, the renewal date, and the amount or the blank.

Ask: Ship it, or change it?
