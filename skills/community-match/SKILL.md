---
name: community-match
description: "Matches a case study to a community that admits that market. Use when choosing a community for a proof, checking a group against a market, or stopping a mismatched post."
license: MIT
---

# Community match

The next proof can go only to a community whose admit list includes that market. A dealership proof does not go to a developer community.

This is for people choosing where a proof belongs. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste the catalog, the communities, and what each community admits. Admit only markets you have already written down.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example.

```json
{
  "catalog": [
    {"id": "01", "market": "Automotive"},
    {"id": "09", "market": "Travel"}
  ],
  "communities": [
    {"name": "North Motors Group", "admits": ["Automotive"]},
    {"name": "Harbour Travel Desk", "admits": ["Travel"]},
    {"name": "Python Developers", "admits": ["Engineering"]}
  ],
  "next": {"id": "09", "community": "Harbour Travel Desk"}
}
```

## Check

From this skill directory:

```bash
python scripts/check.py check input.json
```

Read `pass` and `violations`. If `pass` is false, change the draft and run the script again. Do not delete a violation to make it pass.

## Show this, then stop

Show the case study, the market, and the community that admits it.

Ask: Ship it, or change it?
