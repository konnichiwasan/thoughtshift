# log.md

Append-only system log for the thoughtshift loop. One entry per event.

Entry format:

```
## [YYYY-MM-DD] <kind> | <one-line summary>
<body, free-form prose. 1 to 5 sentences.>
```

Kinds:

- `onboarding` — initial preferences captured
- `daily-read` — a new pick was added to daily-reads/
- `daily-read-swap` — a pick was replaced (reader read a different piece)
- `feedback` — a notable reaction was captured (positive, negative, or pattern-shifting)
- `scan` — a calibration scan was run; recommender prompt was updated
- `miss` — a scheduled pick failed to fire or produce a file
- `correction` — a past entry was wrong; this entry corrects it (do NOT edit the past entry)
- `infra-fix` — operational change (mounting, scheduling, environment)
- `meta` — anything else worth recording

Convention: **never edit past entries.** If something was wrong, append a `correction` entry that references the bad one by date and topic.

---

<!-- Entries below. Newest at the bottom. -->
