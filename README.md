# thoughtshift

Daily long-form reading picks that learn from your ratings, reactions, and preferences.

One long-form piece a day, delivered to your markdown vault. You react. The recommender recalibrates. The bar isn't novelty or eminence or trending-on-X — it's whether a piece reorganizes how you approach a problem you actually have.

```
                   onboarding
                       │
                       ▼
   ┌──── recommender ──── daily pick ──── you read + react
   │           ▲                                  │
   │           │                                  ▼
   │       scan / recalibrate ◀──── ratings + signals + ledger
   │           ▲
   └───────────┘
        (periodic)
```

## Why this exists

Most reading recommenders optimize for engagement (clicks, time-on-page) or social proof (what's trending, who's posting). Neither tells you whether a piece will actually shift how you think.

`thoughtshift` is a personal-scale recommender with a different objective function: **does this reorganize how you approach a problem you have?** It's a small, opinionated system — one piece a day, written to a markdown folder, with a structured feedback block, a 30-day source-diversity ledger, and a periodic *scan* that recalibrates the recommender on your actual ratings instead of your stated preferences.

Stated preferences are noisy. Revealed preferences from rated reads are signal. The scan is the bridge.

## What you get

- A vault scaffold (`templates/`) that drops into any Obsidian-compatible markdown folder
- Three prompt templates (`prompts/`) — recommender, scan, onboarding — that you paste into any capable LLM (Claude, GPT, local model) or wire into a scheduled task
- A tiny CLI (`thoughtshift`) that owns the ledger and renders the prompts with current state pre-filled
- A methodology doc (`docs/methodology.md`) explaining the design decisions

No SaaS. No account. Your reads live in your folder.

## Quickstart

```bash
pip install thoughtshift
thoughtshift init ~/Vault                  # scaffolds daily-reads/, log.md, preferences.md
thoughtshift onboard                       # prints the onboarding prompt; paste into your LLM
thoughtshift next                          # prints the recommender prompt with current ledger
thoughtshift verify                        # HEAD-requests each URL; flags hallucinated ones
thoughtshift scan                          # prints the calibration prompt with your ratings
thoughtshift status                        # shows the ledger + URL health
```

`init`, `onboard`, `next`, `scan` are stateless renderers — they print a prompt to stdout. You paste into your LLM, get back a markdown file or scan report, save it to the vault. The CLI manages state (the ledger, the ratings table) so the prompts always reflect reality.

## The loop

**1. Onboard.** Run `thoughtshift onboard`. Paste the prompt. Give the LLM 3–5 pieces you've recently loved (with one sentence on why), 1–2 you bailed on (why), and a rough sense of the time budget per piece. Save the LLM's output as `preferences.md` in your vault. This is the recommender's starting prior — better than asking "what do you like to read?", which nobody can answer well.

**2. Daily pick.** Run `thoughtshift next`. Paste the prompt — it includes your preferences, the last 30 days of picks, and your most recent feedback signals. The LLM returns one piece, structured as a markdown file with frontmatter and a pitch. Save it as `daily-reads/YYYY-MM-DD-author-slug-title-slug.md`.

**2a. Verify the URL.** Run `thoughtshift verify`. The CLI HEAD-requests every URL in the vault and records the result in the daily file's frontmatter. LLMs hallucinate URLs — sometimes plausibly enough to fool a human skim. This is the line of defense. Failures show up in red in `thoughtshift status`; a failed pick should be replaced before you read it.

**3. Read and react.** Open the file. Fill in:

- `Reaction` — one or two sentences, honest, after you've finished (or bailed)
- `Notes` — optional excerpts that stuck
- `Signal for next pick` — what to push toward / away from, difficulty calibration
- `rating: 1–5` in the frontmatter

**4. Scan (every 2–4 weeks).** Run `thoughtshift scan`. The prompt includes every rated entry in a table, high-to-low. The LLM diagnoses stable patterns — what consistently hits, what consistently misses, where situational signals are misleading — and proposes prompt-level changes for the recommender. You append the scan to `log.md` and update the recommender's hard rules if the diagnosis is convincing.

The scan is the part that matters. It's where revealed preference overrides stated preference.

## Design decisions

These are explained in `docs/methodology.md`. The short list:

- **Thought-shifting is the primary criterion**, not novelty or eminence. A canonical 1972 framework can outscore a perfectly-researched 2025 essay if the framework reorganizes how you think.
- **Recency is a default, not a hard rule.** Most picks are <12 months old. The exception is named: foundational thought-shifting works (Polya-class, Brooks-class). The exception is deliberate, not casual.
- **Source diversity is enforced.** No author, publication, or URL repeats inside a 30-day rolling window. Bucket rotation across categories is a soft secondary rule.
- **Situational signals are tie-breakers.** The Signal block on a single piece reflects how that piece landed — not a stable preference. The recommender uses the rating table as the dominant input.
- **The vault is the database.** No SQLite, no JSON state file. The CLI reads your daily-reads folder. Your reads are portable, greppable, and survive you uninstalling the tool.

## Project layout

```
thoughtshift/
├── README.md                     this file
├── LICENSE                       MIT
├── pyproject.toml
├── docs/
│   └── methodology.md            the longform spec
├── prompts/
│   ├── onboarding.md             initial preference-capture
│   ├── recommender.md            daily pick
│   └── scan.md                   periodic calibration
├── templates/
│   ├── daily-reads/
│   │   ├── README.md             vault conventions
│   │   └── EXAMPLE-2024-01-15-polya-how-to-solve-it.md
│   ├── log.md                    append-only system log
│   └── preferences.md            starting prior, written during onboarding
├── src/thoughtshift/
│   ├── __init__.py
│   ├── cli.py                    typer-based CLI
│   ├── vault.py                  read the vault, build the ledger
│   ├── render.py                 fill prompt templates with state
│   └── scan.py                   build the ratings table from rated files
└── tests/
    ├── test_vault.py
    └── test_render.py
```

## Status

Early. Working but minimal — the surface area is intentionally small. Issues and PRs welcome, especially around: prompt clarity, edge cases in the ledger (timezone handling, multi-author pieces), and additional templates for non-Obsidian vaults.

## License

MIT. See `LICENSE`.
