# cadence-desk

Twelve skills for the operating cadence of a services business. The router names today's desk and the skills that open with it. A desk will not invent a name, a number, or a community.

Monday to Thursday opens the daily desk and the reply desk. Friday opens the weekly desk, the proof calendar, the community match, the pipeline, and the approval log. The first working day of the month opens the monthly desk, the client one-pager, and the renewal roll, including when that day is a Friday. Saturday and Sunday stay on the daily desk. `part: close` adds the day-close desk.

| Skill | When it opens | What it checks |
| --- | --- | --- |
| `cadence-router` | Every morning, and at close | Which desk the date selects, and the companions |
| `daily-desk` | Mon–Thu, and the weekend | Unanswered enquiries, calls, one deliverable, one follow-up |
| `reply-desk` | With the daily desk | One reply per enquiry, using a word from that enquiry |
| `day-close` | When `part` is `close` | Finished lines, and carry-over dated after today |
| `weekly-desk` | Friday, unless the month closes | Proposals, calls, stalled work, one proof for an unused community |
| `proof-calendar` | With the weekly desk | One community gets one proof, and that pair is not repeated |
| `community-match` | With the weekly desk | The community admits that market |
| `pipeline-board` | With the weekly desk | Proposal, call, stalled, won, or lost |
| `approval-log` | With the weekly desk | Pending or live, and live only when the notes say so |
| `monthly-desk` | First working day | Shipped, still open, unbilled hours, three priorities |
| `client-one-pager` | With the monthly desk | One client page, with the amount left blank until it is verified |
| `renewal-roll` | With the monthly desk | Renewals whose date falls in the month |

The script is the gate. Claude or Cursor drafts. The script accepts or rejects. Nothing is sent.

## Install

Claude:

```bash
for name in cadence-router daily-desk reply-desk day-close weekly-desk proof-calendar community-match pipeline-board approval-log monthly-desk client-one-pager renewal-roll; do
  cp -R "skills/$name" "$HOME/.claude/skills/$name"
done
```

Cursor:

```bash
for name in cadence-router daily-desk reply-desk day-close weekly-desk proof-calendar community-match pipeline-board approval-log monthly-desk client-one-pager renewal-roll; do
  cp -R "skills/$name" "$HOME/.cursor/skills/$name"
done
```

Or add the repo:

```bash
npx skills add Arshadiqball/cadence-desk
```

## Command

```bash
python skills/cadence-router/scripts/check.py check skills/cadence-router/examples/input.json
python skills/daily-desk/scripts/check.py check skills/daily-desk/examples/input.json
python skills/weekly-desk/scripts/check.py check skills/weekly-desk/examples/input.json
python skills/monthly-desk/scripts/check.py check skills/monthly-desk/examples/input.json
python skills/proof-calendar/scripts/check.py check skills/proof-calendar/examples/input.json
python skills/client-one-pager/scripts/check.py check skills/client-one-pager/examples/input.json
python skills/reply-desk/scripts/check.py check skills/reply-desk/examples/input.json
python skills/day-close/scripts/check.py check skills/day-close/examples/input.json
python skills/community-match/scripts/check.py check skills/community-match/examples/input.json
python skills/pipeline-board/scripts/check.py check skills/pipeline-board/examples/input.json
python skills/approval-log/scripts/check.py check skills/approval-log/examples/input.json
python skills/renewal-roll/scripts/check.py check skills/renewal-roll/examples/input.json
```

The proof catalog for the fifteen case studies is `skills/proof-calendar/examples/catalog.json`. Paste it into the draft and fill the log from communities you have already used.

## Test

```bash
python -m unittest discover -s tests -v
```

Python 3.11 or newer. The standard library is enough.

## What it does not do

It does not send, post, submit, or log into an account. It does not book a call. A missing hours file leaves the unbilled lines empty. An unverified invoice leaves the amount blank. The last step is a question: ship it, or change it?
