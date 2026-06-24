# Methodology

This document explains why `thoughtshift` is shaped the way it is. The short README is the pitch; this is the design rationale.

## 1. The objective function

Most reading recommenders optimize for something other than what the reader actually wants. Engagement systems optimize for time-on-page. Social systems optimize for what's circulating among people you follow. Curation lists optimize for prestige — who's writing, where it ran, which canon it belongs to.

These are all proxies. The thing a serious reader actually wants from a long-form piece is closer to: **does this reorganize how I approach a problem I have?** That's the objective `thoughtshift` optimizes for. Call it *thought-shifting*.

The objective is deliberately not "is this novel," "is this well-researched," "is the author eminent," or "is this recent." Those are inputs to whether a piece thought-shifts — necessary in many cases, sufficient in none. A perfectly-researched survey of an unfamiliar macro-historical trend will score low if it doesn't change how you think about anything you can act on. A 1972 systems-thinking primer can score the highest piece of the year if it does.

This objective is intentionally subjective. The whole feedback loop exists because we don't think it can be modeled in advance — only learned per-reader.

## 2. The unit of state: the daily file

Each pick is one markdown file in `daily-reads/`. Filename pattern:

```
YYYY-MM-DD-author-slug-title-slug.md
```

Frontmatter:

```yaml
---
type: daily-read
date: 2024-01-15
title: How to Solve It
author: George Polya
publication: Princeton University Press
url: https://example.org/polya-how-to-solve-it
url_verified:          # filled by `thoughtshift verify`
difficulty: deep
read_time_min: 30
status: unread         # → read | skipped
rating:                # 1–5 once read
tags: [problem-solving, heuristics]
---
```

Body sections:

- **Pitch.** Written by the recommender. Why this piece, why now. 3–6 sentences.
- **Reaction.** Written by the reader after reading. Honest. Even one sentence is enough.
- **Notes.** Optional excerpts that stuck.
- **Signal for next pick.** "More of X, less of Y, difficulty was right / too dense / too thin."

Why one file, not a database row: the file is greppable, portable, survives the tool, and works offline. The vault is the database.

## 3. Source diversity

A 30-day rolling window enforces:

- No repeat **author** within 30 days.
- No repeat **publication** within 30 days.
- No repeat **URL** ever (this is just sanity).

Secondary, soft rule: bucket rotation. Picks come from different ecosystem corners — mainstream magazines, niche substacks, personal blogs, academic essays, company engineering blogs, foundation/think-tank papers, archive deep-cuts. If three picks in a row come from the same bucket, the next pick must shift.

Diversity is a hard constraint because narrow reading ruts are silent failure modes. A great recommender will follow a positive signal too aggressively and produce a six-week cluster of "AI safety from EA-adjacent substacks." The diversity ledger is the seatbelt.

## 4. Recency: default with a named exception

Default: nothing older than 12 months from today's date.

Why a recent-bias default at all? Because the most common failure mode of a "great reading list" is calcifying into a canon — same 40 essays everyone has already read, recycled forever. A reader who wants the canon already knows where to find it. The system is more useful for keeping a feed of fresh, recent, high-quality long-form in front of them.

Exception: foundational thought-shifting works. Some pieces — Polya's "How to Solve It" (1945), Brooks' "No Silver Bullet" (1986), Christopher Alexander's "A Pattern Language" (1977) — have demonstrably reorganized how a field thinks and stay relevant precisely because they are foundational, not because they are timely. These are eligible.

The exception is **named and deliberate**, not casual. The recommender should not invoke it more than ~1 in 6 picks. When invoked, the pitch must explain why this older piece earns its slot over any recent piece in the same domain.

## 5. The scan: revealed > stated

After two to four weeks of reads, run `thoughtshift scan`. The scan does three things:

1. **Builds the ratings table.** Every rated daily file, sorted high-to-low, with the reader's reaction quote and signal text inline.
2. **Diagnoses patterns.** What consistently hits? What consistently misses? Where do situational signals disagree with the rating record?
3. **Proposes prompt edits.** Specific changes to the recommender's hard rules, down-weights, and up-weights, justified by the table.

The scan is where the system gets smarter. The recommender prompt is *not* meant to be static. Each scan produces a small, justified diff against the recommender's rules. Over months, the recommender adapts.

Crucially, the scan privileges **revealed preference over stated preference**. A reader who said in onboarding "I want more economics" but rated all three economics picks at 2/5 should get fewer economics picks, not more — and the scan is what surfaces that.

The same logic applies to per-piece Signal blocks. Those Signals reflect how a single piece landed in a single mood. They are tie-breakers, not steering wheels. If the rating table shows the reader consistently rates systems-thinking primers at 5 and macro-historical surveys at 2, but the most recent Signal said "more historical context," the scan should flag the conflict and prefer the rating-table signal.

## 6. Onboarding: don't ask what they like

The single worst question to ask a reader is "what do you like to read?" Nobody can answer it accurately, and the answers people give are skewed toward what they think they *should* like. (Surveys have known this for decades.)

The onboarding prompt instead asks:

- Name 3–5 long-form pieces you've read in the last year that you'd recommend to a friend.
- For each, one sentence on why.
- Name 1–2 pieces you started but bailed on. Why.
- Roughly how much time per day for reading.
- Any topics you're actively trying to avoid (not because they're bad — because they're noisy for you right now).

The LLM produces a `preferences.md` document with the implied taste signature. This is the recommender's starting prior. It's wrong about half the things — and that's fine. The scan corrects it.

## 7. What the system explicitly does not do

- **No "for you" personalization on topic only.** Topic affinity is too weak a signal. Two pieces in the same topic can score 5 and 1 for the same reader.
- **No social signals.** The recommender doesn't look at what's trending, what's being shared, or what other readers rated. Personal signal only.
- **No automatic graduation.** Pieces stay in `daily-reads/` until the reader decides to elevate them to a sources / knowledge folder. The tool doesn't move files.
- **No nag-mode.** If you skip a day, the next day's pick is just the next day's pick. No catch-up.
- **No engagement metrics.** Reading time, scroll depth, completion percentage — none of it is tracked. The only signal is what the reader writes into the Reaction and rating fields.

## 8. Failure modes to expect

- **Reaction-drift.** The reader stops writing reactions because they're busy. The recommender has no signal. Mitigation: a minimal one-line reaction is fine. Even "DNF, too dense" is signal.
- **Over-fitting to a hot Signal.** A single strongly-worded Signal block ("more of X") gets followed three picks in a row. Mitigation: diversity ledger + the scan's rebalancing.
- **Canon-drift.** Recommender starts leaning on the foundational exception too often. Mitigation: scan caps the rate.
- **The LLM hallucinates URLs.** Real and persistent risk. Treated as a first-class concern, not an aspiration. Every pick is followed by an actual `thoughtshift verify` pass — a HEAD request (falling back to GET) against the URL, with the result written back into the daily file's frontmatter as `url_verified:`. The recommender prompt is also written to refuse fabrication: it instructs the LLM to leave the URL blank rather than invent one it cannot stand behind, because verification will catch it. Failed verifications are surfaced in `thoughtshift status` so a broken pick cannot quietly sit in the vault.

## 9. Why a CLI at all, instead of just prompts

The prompts are the methodology. The CLI exists for one reason: to keep the prompts in sync with state.

When you run `thoughtshift next`, the CLI reads your vault, builds the current ledger, formats it as a table inside the recommender prompt, and prints the result. You paste that into your LLM. The LLM doesn't have to ask "what have you read recently" — the answer is already in the prompt. Same for `scan`: the ratings table is rendered with current data and embedded in the calibration prompt.

The CLI is intentionally thin. It has no opinions about how to run the LLM, no API keys, no provider abstraction. Print prompts, parse markdown, manage the vault.

## 10. Suggested cadence

- **Onboarding**: once, when you start.
- **Daily pick**: once a day, ideally as a morning automation (a scheduled task in any agent framework that has scheduling).
- **Reaction**: end-of-day or whenever you finish (or bail).
- **Scan**: every 2–4 weeks, or whenever the recommender feels off. The scan is cheap. Run it often.

A note on automation: the daily-pick step is the only one worth scheduling. The reaction step requires you. The scan should be deliberate — run it when you want to recalibrate, not on a schedule. Scheduled scans tend to produce noisy diffs.

A note on verification: `thoughtshift verify` is a step in the daily loop, not an optional advanced command. Run it after each pick is saved (or pipe it into the same automation that saves the LLM output). A pick whose URL has never been verified will appear in `thoughtshift status` with a yellow `unchecked` marker, and a pick whose URL failed verification will appear in red. The cost is one HTTP request per pick; the benefit is that the vault never silently accumulates dead links.
