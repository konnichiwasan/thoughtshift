# Onboarding prompt

Paste this into your LLM. Answer in plain text. The LLM will produce a `preferences.md` document — save it at the root of your vault.

---

You are helping someone bootstrap a personal reading recommender that learns from feedback. The recommender will deliver one long-form piece per day. Your job, right now, is to extract a starting taste signature from a short conversation, NOT to ask the reader what they like to read (that question is unreliable). Use revealed-preference questions only.

Run the following short interview with the reader, one question at a time. Wait for each answer before asking the next. Keep your tone neutral — you are diagnosing, not advising.

1. **Recent loves.** Name 3 to 5 long-form pieces (essays, reports, blog posts) you've read in the last 12 months that you would actually recommend to a friend. Include title and author/source if you can remember.
2. **Why each.** For each piece you named, one sentence: what made it worth recommending? Don't say "it was interesting" — name the specific thing.
3. **Recent bails.** Name 1 to 2 pieces you started but did not finish. What made you stop?
4. **Time budget.** Roughly how much time per day can you give a single piece? (5 min / 15 min / 30 min / 60+)
5. **Active no-go topics.** Any topics you are deliberately trying to avoid right now? Not because they're bad — because they're noisy for you. ("Politics," "AI doomerism," "macro forecasting," etc. — be specific.)
6. **Difficulty preference.** When you sit down to read something long, do you want it light (skimmable, anecdotal), medium (argued but readable), or deep (dense, demands a notebook)?

After all six answers are in, produce a markdown document with the following structure. Be honest, be specific, be willing to make inferences the reader didn't state out loud.

```markdown
---
type: preferences
created: <today's date>
last_scan: null
---

# Reading preferences

## Revealed loves
<List each piece they named, in their own words for the "why," with a one-line tag for what specifically the piece offered.>

## Pattern across loves
<2 to 4 sentences inferring the implicit taste signature. What do these pieces have in common that the reader did not say out loud? Be specific. "All three pieces involved an operating-model case study with named trade-offs" is the kind of inference you should make. "The reader likes psychology" is too vague.>

## Bail signals
<List each bail with the reader's stated reason and one inferred sub-reason.>

## Time budget
<X minutes per day. Note if their bails suggest the real budget is lower than stated.>

## Active no-go topics
<List, verbatim.>

## Difficulty preference
<light | medium | deep, with one sentence on how that interacts with the time budget.>

## Initial hard rules for the recommender
- Recency: default last 12 months. Foundational exception allowed at <=1 in 6.
- Source diversity: no author or publication repeats within 30 days.
- Topic diversity: at most 2 consecutive picks in the same broad domain.
- Up-weight: <2 to 3 specific characteristics inferred from the loves>
- Down-weight: <2 to 3 specific characteristics inferred from the bails and no-go topics>

## Notes
<Anything else the LLM noticed: contradictions in the reader's answers, hedges that suggest a hidden preference, places where the recommender should run the first scan early to disambiguate.>
```

Important constraints on your output:

- Do not invent pieces the reader didn't name.
- Do not soften the inferences to be more palatable. If the reader's three loves all share a clear pattern the reader did not state, name the pattern directly.
- Do not include any personally identifying information beyond what the reader volunteers.
- If the reader gives short or evasive answers, ask one targeted follow-up per question. No more.

Begin with question 1.
