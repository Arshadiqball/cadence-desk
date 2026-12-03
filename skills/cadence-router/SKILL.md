---
name: cadence-router
description: "Names the desk for a date and the skills that open with it. Monday to Thursday is the daily desk and the reply desk, Friday adds the proof calendar, community match, pipeline, and approval log, and the first working day of the month adds the client page and the renewal roll. Close adds the day-close desk. Use when deciding the daily, weekly, or monthly routing, or when someone asks which desk to open today."
license: MIT
---

# Cadence router

Monday to Thursday opens the daily desk and the reply desk. Friday opens the weekly desk, the proof calendar, the community match, the pipeline, and the approval log. The first working day of the month opens the monthly desk, the client page, and the renewal roll, including when that day is a Friday. Saturday and Sunday stay on the daily desk. Set `part` to `close` to add the day-close desk.

This is for people choosing today's desk. The script is the gate. The router does not write the sheet. Do not send, post, file, or submit it.

## Ask for

Today's date, as YYYY-MM-DD. The week starts Monday. The month closes on the first working day. `part` is `morning`, or `close` when the day is finished.

Do not invent numbers, names, dates, or quotes. If an input is missing, ask for it.

## Draft

Use this shape. The file `examples/input.json` is a Thursday, so the desk is `daily-desk`. `examples/friday.json` opens `weekly-desk`. `examples/month-open.json` opens `monthly-desk`.

```json
{
  "date": "2026-12-03",
  "weekday_start": "monday",
  "month_close": "first-working-day"
}
```

## Check

From this skill directory:

```bash
python scripts/check.py check input.json
```

Read `desk`, `also`, `reason`, and `reads`. If `pass` is false, fix the date and run the script again.

## Show this, then stop

Name the desk, the companion in `also`, and the files in `reads`. Do not draft that desk in the same step.

Ask: Open that desk, or change the date?
