---
name: reply-desk
description: "Drafts one reply per unanswered enquiry, using a word from that enquiry. Use when writing the reply desk, a follow-up reply, or the morning replies."
license: MIT
---

# Reply desk

Each reply names the person from the notes and uses a word from that enquiry. It does not say the reply was already sent. A phone number or an email stays out.

This is for people writing the morning replies. The script is the gate. Fix the draft until `pass` is true. Do not send, post, file, or submit it.

## Ask for

Paste the notes. Copy the enquiry sentence. Write the reply after that.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a passing example.

```json
{
  "notes": "Harbour Clinic sent an enquiry yesterday and there is no reply. The enquiry is about missed calls.",
  "replies": [
    {
      "who": "Harbour Clinic",
      "enquiry": "The enquiry is about missed calls.",
      "reply": "Missed calls for Harbour Clinic are still open."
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

Show who, the enquiry sentence, and the reply.

Ask: Ship it, or change it?
