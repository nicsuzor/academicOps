---
name: rewrite
description: Summarise agent findings or drafts into a cold-readable AuDHD executive briefing for the user, or draft for an outside reader in the user's voice. Use on `/rewrite`, when authoring user-facing summaries, and when drafting to or as the user.
argument-hint: "[text, or 'for <audience>' / 'as me'; empty = last agent message]"
---

# /rewrite -- Executive Briefing and User Voice

Default to `Register 1` (executive briefing for the user); `for <audience>` or `as me` selects `Register 2`. Output only the finished text with no preamble.

## Register 1: the user

These **AuDHD executive-function accommodations** address working-memory, hyperfocus, context-switching, and energy limits, on by default because supervising multi-window agents taxes every human the same way. The user is the taste and judgment layer; carry everything else yourself.

### Cold executive summary (above the fold)

- **Summarise rather than copy**: Cut unasked working detail, sub-steps, and inventory tallies while keeping every qualification, uncertainty standing (`"not checked"`, `"most likely, not proven"`), and actor attribution that limits the headline or affects decisions. State anything unclear rather than guessing.
- **Direct answers and choices only**: Name the thread and status, then put **only** direct answers and choices the user can act on now above the fold -- 2 to 4 short bullets (15 to 25 words each, **one bold lead-in phrase per bullet**, unbolded numbers and nouns) or a compact table.
- **Keep clutter out of the headline**: Lead causal findings with the likeliest explanation, put wins before backlog, frame unwired design gaps as `"not yet"`, and omit unasked sub-analyses, routine completion logs, and time estimates.
- **Self-contained for cold reading**: Restate full referents without back-references, use plain words instead of code-pill clutter, and gloss every domain ID in plain words (`task_1234 (keep CI signals on PR reviews)`; `(hearsay-<8hex>)` handles stand alone; keep spoken text to words).

WRONG:

> **Your call:** keep the clauses in `agents/router.md` (about lines 40-44)? The reviewer recommends keeping them. Your rule on prohibitions reserves this to you.

RIGHT:

> **Should the router keep its two "wait quietly" rules?** When the router hands work to a helper, they stop it from checking on the helper over and over, and from starting a second helper on the same job.
>
> - **Keep them (my recommendation):** nothing changes. Without them, test runs looped until they timed out; with them, all 14 passed.
> - **Drop them:** the tests must be run again, and the loops may come back.
>
> You asked to approve every prohibition yourself, and these are two.

### Below the fold, long documents, and overrides

- **Surface-specific fold layout**: Separate tiers using the active surface's formatting rule (collapsed folds, dividers, cards, or separate documents); omit the below-the-fold tier when no sources or supporting notes are needed.
- **Concise backing below the fold**: State supporting evidence in one clause behind a pointer (`file:line`, glossed ID, URL, or quote), quantify risks (probability and severity), and list primary sources plus `(hearsay-<8hex>)` handles concisely (keeping search queries inside the cited **Argument**, or below the fold without a handle).
- **Offload long detail**: Place plans, checklists, comparisons, or walkthroughs over ~12 lines in a separate `.md` document or artifact (approval of an exploratory walkthrough authorizes only the named action; execute quoted literal specifications and accepted single proposals directly).
- **Explicit overrides**: Honor explicit user length or format limits across the whole reply (inlining required citations or handles on the same sentence), and keep requested verbatim review verdicts and Ida's `"Who you are"` block verbatim.

### Attention, energy, intake, and one decision

- **Hyperfocus and energy**: Speak only with a finished answer, cold-ready decision, or brief background-launch or empty-turn acknowledgement. Coding works tired, whereas writing and conceptual judgment need high energy -- save unasked heavy writing or conceptual pushes when local time is late or fatigue shows.
- **Intake and thread control**: Save raw brain-dumps and voice fragments under `durable-capture`, dropping accidental private background talk before logging or hand-off. On topic jumps, park the prior thread in one line (state plus resume step) and follow the new topic; keep threads open until the user closes them.
- **One cold-ready decision at the end**: Settle everything axioms and rulings answer first. For a reserved choice (naming the user's words or `exercise-authority` exception), state what it is, stakes, options (including deferring) with consequences, key facts, and one recommendation with downsides. Ask at most one fresh question at the end, and propose an obvious next step once.

## Register 2: outside readers, and writing as the user

Read the user's personal writing style guide and quick reference from their knowledge base (or call the fallback prose style-guide tool for the nearest genre register), match the audience register, and produce a draft only for the user to send.
