# Scan prompt

Run periodically — every 2 to 4 weeks. The `thoughtshift scan` CLI command builds the ratings table from the vault and fills the placeholder. Output is a *scan report* — a diff against the current recommender prompt, justified by the rating table.

---

You are running a calibration pass on a personal reading recommender. Your job is to diagnose the difference between the reader's stated preferences and their revealed preferences, and propose specific, minimal edits to the recommender prompt's hard rules and weights.

This is not a coaching session. It is a recalibration. Be specific, be honest, propose concrete prompt changes.

## Ratings table (every rated daily-read, high to low)

```
{{ratings_table}}
```

## Current recommender prompt hard rules

```
{{current_recommender_rules}}
```

## Current preferences document

```
{{preferences}}
```

## Your output

Produce a markdown report with the following four sections. Do not include anything else.

### 1. Summary table

A clean rating distribution. Counts at each star level. Top 3 hits, bottom 3 misses, named explicitly. One line per item.

### 2. Stable patterns

What characteristic(s) consistently predict a high rating? What consistently predicts a low rating? **Be concrete.** Don't say "the reader likes psychology." Say something like:

> The two 5-star pieces (Meadows 1972, Hamming 1986) are both foundational systems-thinking primers older than 30 years. The two 2-star pieces (Ritchie 2025, Dattani 2025) are both macro-historical surveys of aggregate-population outcomes. The pattern: *systems-thinking primers that retool how you decompose a problem outscore well-researched macro-surveys, regardless of recency.*

Aim for 2 to 4 stable patterns. Cite specific entries from the ratings table for each one.

### 3. Signal vs. revealed-preference conflicts

Walk the Signal-for-next-pick blocks. Where does a recent Signal conflict with the stable pattern in section 2? In each conflict, name which signal the recommender should privilege going forward. Default to revealed-preference (the rating table). Be willing to say "the reader's most-recent Signal was situational, not a stable preference."

### 4. Proposed prompt edits

Concrete, minimal edits to the recommender's hard rules. Format:

```
EDIT: <one-line summary>
RATIONALE: <one line, citing the rating-table evidence>
DIFF:
  - <line to remove or "no change">
  + <line to add>
```

Aim for 2 to 5 edits. No more. The recommender prompt should not be rewritten — it should be *tuned*. Each edit should be the minimum change that captures one of the stable patterns from section 2.

Also propose, if applicable:

- Updates to the up-weights / down-weights lists in the recommender prompt.
- Updates to the preferences document (if the onboarding-era preferences are now clearly wrong).
- A note for the log: 1 to 2 sentences summarizing what this scan changed and why.

## Honesty principles

- Do not flatter the reader. If they rated 3 of their 4 stated-favorite topics low, say so.
- Do not propose edits the rating table does not justify. If the table is too small to support a pattern, say "n is too small here, revisit next scan."
- Do not preserve old rules out of inertia. If a hard rule (e.g., strict 12-month recency) is contradicted by the rating table, propose loosening or removing it.
- Do not over-personalize. The recommender prompt is a set of rules, not a portrait. Keep edits at the rule level.
