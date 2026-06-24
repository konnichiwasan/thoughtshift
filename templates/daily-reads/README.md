# daily-reads/

One file per day. A recommended long-form piece, plus a structured feedback block.

After reading (or skipping), fill in **Reaction**, optionally **Notes**, and **Signal for next pick**, then set `rating` in the frontmatter. The next day's pick reads recent files to learn taste.

Filename: `YYYY-MM-DD-author-slug-title-slug.md`.

## Frontmatter schema

```yaml
type: daily-read           # always
date: YYYY-MM-DD
title: <piece title>
author: <author>
publication: <publication or blog name>
url: <full URL>
url_verified:              # filled by `thoughtshift verify`
difficulty: light | medium | deep
read_time_min: <integer>
status: unread             # → read | skipped
rating:                    # 1-5 after reading, blank if skipped
tags: [<topic-tag>, ...]
```

## Body sections

- **Pitch.** Written by the recommender. Why this piece, why now.
- **Reaction.** Yours, after reading or bailing. Honest. Even one line is fine.
- **Notes.** Optional. Excerpts that stuck.
- **Signal for next pick.** What to push toward / away from for the next day. Treated as a tie-breaker by the recommender, not a hard preference change.

## Conventions

- **Source diversity is enforced.** The recommender will not pick an author, publication, or URL that appears in the last 30 days of this folder.
- **Recency.** Default last 12 months. Foundational older pieces are eligible but rare (~1 in 6).
- **Append-only log.** Edit `../log.md` to record system-level events (new picks, scans, swaps). Do not edit past log entries — append corrections.

See `docs/methodology.md` in the thoughtshift repo for the design rationale.
