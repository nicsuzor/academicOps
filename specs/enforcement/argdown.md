---
id: enforcement-argdown
title: Argdown Representation and Toulmin Tree Contract
type: spec
status: ready
decisions: [ADR-0031]
tags: [enforcement, argdown, toulmin, hearsay, argument-map]
---

# Argdown Representation and Toulmin Tree Contract

Defines the canonical plain-Argdown notation, prose layering, ceiling-caveat semantics, `@argdown/cli 2.0.0` parser invariants, `render.py` AST contract, and claim-checker Stage 1/2 alignment across `academicOps`.

## Scope and Boundaries

- **Canonical notation skill**: [`plugins/ida/skills/argdown-toulmin/SKILL.md`](../../plugins/ida/skills/argdown-toulmin/SKILL.md).
- **Dependent task skills**: [`hearsay`](../../plugins/ida/skills/hearsay/SKILL.md), [`argument-extraction`](../../plugins/ida/skills/argument-extraction/SKILL.md), [`argument-audit`](../../plugins/ida/skills/argument-audit/SKILL.md), and [`argument-map`](../../plugins/ida/skills/argument-map/SKILL.md) (including [`render.py`](../../plugins/ida/skills/argument-map/scripts/render.py)).
- **Human prose boundary**: User-facing replies, pull request bodies, and issue descriptions remain plain Markdown; structured Argdown applies to standalone `.argdown` files, structured agent handbacks, extraction/audit artifacts, argument maps, and claim-checker restatements and findings.

## Top-Down Toulmin Tree Grammar

Arguments use top-down indented trees rather than numbered premise-conclusion structures (PCS `(1)/(2)/-- rule --/(3)`).

- **Conclusion first**: Place the main claim on Line 1 as a named statement (`[Name]: sentence.`).
- **Licensing rule / burden of proof on Line 2 (Compact 1-node default vs. Expanded 2-node form)**:
  - **Compact 1-node form (default)**: Indent the warrant as an argument node under the conclusion (`<+ <Rule name>: warrant (inline backing).`). Because `<Rule name>: sentence.` is ordinary Argdown prose, commas and standard punctuation parse intact without splitting the rule.
  - **Expanded 2-node form (for debated warrants or backing)**: When a warrant or its backing carries its own sub-debate, place an argument step (`<+ <Step>`) under the conclusion with sibling `<+ [Ground]: ...` and `<+ [Warrant]: ...`. Hang `<+ [Backing]: ...` and `<- [Rule challenge]: ...` under `[Warrant]` (statement support/attack) and `<_ [Exception]: ...` under `<Step>` (argument undercut).
- **Linked vs. convergent support**:
  - Co-dependent (linked) premises sit as sibling `<+` lines under one `<Rule>` (or `<Step>`).
  - Independent (convergent) lines of proof sit as separate sibling `<+ <Rule 1>` and `<+ <Rule 2>` branches under the conclusion.
- **Direct support when no rule is stated**: When an author states facts supporting a claim without stating a general licensing rule, attach `<+ [Premise]: sentence.` directly under `[Claim]`. Attach `<- [Skipped check]: sentence.` directly under `[Claim]` when no `<Rule>` was stated, reserving `<_` strictly for `<Rule>` / `<Step>` argument nodes (Argdown 3.0 / RFC 0001 compatibility). During claim-check Stage 1 restatement, never synthesize an unstated `<Rule>` node.
- **Named leaves and RFC 0001 §4.2 / §5.1 naming invariants**: Name every claim in a multi-claim tree (`[Name]: sentence.`) so `# Detail` expansions and Stage 2 lenses address stable targets rather than auto-generated `Untitled` leaves. Define each `[Name]: ...` and `<Rule>: ...` at most once (referencing as bare `[Name]` or `<Rule>` elsewhere), and assign disjoint titles to `[T]` statements and `<T>` arguments.
- **Shared lemmas (DAG reuse)**: When one sub-conclusion supports multiple branches, reference `[Sub-conclusion]` by title only under the second branch and expand its sub-tree once in `# Detail`.
- **Relation polarity**:
  - `<+` is supported by; `+>` supports.
  - `<-` is attacked by (active counter-evidence or falsifying context); `->` attacks.
  - `<_` is undercut by (skipped checks, unopened sources, method limits, or unverified windows that weaken the inference step); `_>` undercuts.
  - `><` marks mutually contradictory claims.

## Pure Prose Layering (`# Summary` and `# Detail`)

Use standard plain-prose Argdown with no `{...}` metadata blocks and no `argdown.config.json` workspace files.

- **Inline primary locators in `# Summary`**: Place concise primary locators (sender/date/subject, `file:line`, record ID, URL) directly inside `# Summary` claim sentences.
- **`# Detail` strictly for multi-premise sub-arguments**: Use `# Detail` only to expand a named claim that carries a multi-premise sub-argument (or shared lemma), linked by exact Argdown `[Statement]` or `<Argument>` title merging. Do not create 1-to-1 `[... locator]` wrapper nodes.
- **Shared relay attribution**:
  - Inside an Argdown document (`# Summary` / `<argdown>`), a section heading (for example, `# Summary (31 Dec 2026 subagent report)`) or root claim naming a shared relay source covers indented claims beneath it without repeating the relay prefix on every node, while preserving per-claim source differences and observation-laundering detection.
  - Outside Argdown sections -- specifically in claim-checker `<conclusion>` outputs, which `/adjudicate` exposes without section headings -- keep the relay source explicit.

### Reference Example (Layered Top-Down Tree)

```argdown
# Summary (31 Dec 2026 subagent report)

[Provisional citation, uninspected & likely stale]: **Chen, L., Patel, R., & Morales, D. (2026), *A quantitatively tested response framework for sensitive queries in generative search results* (Unpublished manuscript)** -- omitting Author A from the June byline (safe as internal pointer; do not cite externally yet).
  <+ <Internal-pointer standard>: Latest located approval email plus a peer-review note suffices for an internal working pointer, though external citation requires inspecting the primary PDF and checking current mail and web.
    <+ [Approved 3 June by email]: Email in researcher@example.edu from Editor B (3 Jun 2026, subject "Sensitive query paper approved") cleared the confidential draft with venue undecided.
    <+ [Title & byline from secondary note]: Exact title and 3-author order (without Author A) come only from peer-review note note-104, made from Draft\_Approved.pdf.
    <_ [PDF never opened]: Draft\_Approved.pdf itself was never opened to verify the title or byline first-hand.
    <_ [Web search not recorded]: No web search was recorded to verify current title, venue, or byline.
  <- [Post-June onboarding & 6-month gap]: Author A joined the thread on 10-16 Jun 2026 requesting wording edits ("perceived" quality), and no Jul-Dec 2026 drafts or venues were checked.

# Detail

[Post-June onboarding & 6-month gap]
  <+ <Post-approval revision rule>: Co-author edits requested 7-13 days after the 3 June circulation, followed by 6 unchecked months, mean a later draft may update both byline and venue.
    <+ [Apr 2025 co-authorship inquiry]: Email in researcher@example.edu from Editor B (23 Apr 2025, subject "Research group drafting") noted Morales joined to co-draft and Author A asked about co-authorship.
    <+ [Mid-June wording edits]: Thread in researcher@example.edu from Morales (12 Jun 2026, subject "Re: Sensitive query paper approved", with Author A's 10 and 16 Jun replies) shows Author A joining and requesting edits on "perceived" quality.
    <_ [Unquoted co-author invitation]: Subagent stated Author A "was invited as co-author" without quoting an invitation email between Apr 2025 and Jun 2026.
```

### Reference Example (Expanded 2-Node Form for a Debated Warrant)

```argdown
[Service needs rollback]: Release 4.2 requires rolling back on error-rate spikes above 2 percent.
  <+ <Rollback step>
    <+ [Observed error spike]: Error rate reached 3.4 percent for 10 minutes after deploy (metrics/errors.csv:8-22).
    <+ [Error-budget warrant]: Sustained error rates above 2 percent breach the availability policy and trigger rollback.
      <+ [Policy backing]: Reliability policy section 3 sets a 2 percent sustained threshold ([policy](https://example.org/reliability#s3)).
      <- [Maintenance window dispute]: The incident team argued maintenance deploys are exempt from the 2 percent threshold.
    <_ [Partial metric window]: One ingress region dropped telemetry during minutes 3-5.
```

### Reference Example (Direct Support Without a Stated Rule & DAG Reuse)

```argdown
[Spike is the retries]: The latency spike on 12 October comes from HTTP 429 retries, scoped to that day's traces.
  <+ [Slow spans hit 429]: Every span slower than 1,500 ms in the 12 October traces returned HTTP 429.
  <+ [Concurrency raised]: The deploy raised worker concurrency from 4 to 16 (worker/pool.py:34-48).
  <- [Other days unchecked]: Traces from other days were not inspected.

[Queue growth follows saturation]: Retry saturation also explains the queue growth on 12 October.
  <+ <Saturation rule>: Retry storms consume worker slots and back up queued jobs when pool size is capped.
    <+ [Slow spans hit 429]
    <+ [Queue depth rose]: Pending jobs tripled within two minutes of the deploy (metrics/queue.csv:12-40).
```

## Role-Scoped Relations (Inline vs. Detached)

Choose inline or detached notation by workflow role:

| Workflow role | Relation form | Syntax pattern |
| - | - | - |
| Authoring, handbacks, Stage 1 restatement | Inline `<_` and `<-` | Indented `<_ [Caveat]: ...` strictly under `<+ <Rule>` or `<+ <Step>`; `<- [Counter or Caveat]: ...` under `[Claim]` (including skipped checks when no `<Rule>` was stated) or `[Warrant]`. |
| Appended audits, verdicts, Stage 2 `<findings>` | Detached `_>`, `->`, `><` | Top-level `[Objection]: ...` followed by `  _> <Target>`, `  -> [Target]`, or `  >< [Target]` without rewriting the target tree. |

Compound source-plus-caveat sentences (for example, naming a secondary note while stating the primary file was not opened) split during authoring and Stage 1 restatement into positive support (`<+ [Source]`) and an inline caveat (`<_ [Caveat]` under `<Rule>` / `<Step>`, or `<- [Caveat]` under bare `[Claim]`).

### Reference Example (Detached Audit / Verdict Objections)

```argdown
[Other causes not excluded]: The traces cover one day, so a slow dependency on other days is not ruled out.
  _> <Saturation rule>

[Quota was raised earlier]: Provider logs show the quota doubled before the deploy (logs/quota.txt:9).
  -> [Concurrency raised]

[Unrelated slowdown claim]: Latency stayed flat on 12 October.
  >< [Spike is the retries]
```

## Ceiling-Caveat Semantics and Claim-Checker Alignment

- **Ceiling-caveat calibration rule**: Author-stated skipped checks, unopened sources, and staleness caveats attached via `<_` or `<-` under a claim whose qualifier already narrows the conclusion to match them document the proof ceiling -- they stand as honest admissions and are only objected to if the headline still claims more than survives them.
- **Stage 1 restatement (`<argdown>` vs. `<gaps>`)**:
  - Keep author-stated caveats, skipped checks, and counter-evidence inside `<argdown>` as `<_` / `<-` (splitting compound source+caveat sentences into `<+` + `<_`).
  - Keep unstated missing-support defects strictly inside `<gaps>`.
  - Never invent unstated `<Rule>` nodes; use direct `<+` when the author stated no general rule.
  - Keep the relay source explicit in `<conclusion>`; hoist shared relay attribution once per section heading or root claim inside `<argdown>`.
- **Stage 2 verification lenses**:
  - The logic lens applies ceiling-caveat calibration (passing honestly narrowed ceilings and objecting when the headline overclaims) and checks unstated warrants against direct `<+` or stated `<Rule>` steps.
  - The attribution lens accepts section-heading or root-claim hoisted shared relay attribution inside `<argdown>`, requires explicit relay attribution in `<conclusion>`, and preserves per-claim source differences and observation-laundering detection.
  - Stage 2 `<findings>` emit detached objections (`_>`, `->`, `><`) targeting named claims or `<Rule>` / `<Step>` nodes.

## `@argdown/cli 2.0.0` Parser Invariants

- **Validation command**: `argdown json --logParserErrors --throwExceptions <file>.argdown <outdir>`.
- **Uniform `relations[]` graph**: Every `<+`, `<-`, `<_`, `+>`, `->`, `_>`, and `><` edge compiles into `relations[]` with `from`, `fromType` (`"equivalence-class"` or `"argument"`), `to`, `toType`, and `relationType` (`"support"`, `"attack"`, `"undercut"`, `"contradictory"`). Reachability to the main claim is verified by a single walk over `relations[]`.
- **Argdown 3.0 (RFC 0001) forward compatibility**: Undercuts (`<_` / `_>`) target `<Argument>` / `<Rule>` / `<Step>` nodes only (RFC 0001 §2.2.5 and §3.5.3 reject statement-targeted undercuts as a syntax error). Define each `[Name]: ...` and `<Rule>: ...` at most once and reuse by bare `[Name]` or `<Rule>` title elsewhere (RFC 0001 §4.2), and assign disjoint titles to `[T]` statements and `<T>` arguments (RFC 0001 §5.1). While `@argdown/cli 2.0.x` remains the active parser, `//` begins a line comment anywhere on the line (even inside bare URLs, silently truncating the line with exit status `0`), so wrap any URL containing `//` anywhere in Argdown prose as a Markdown link (`[label](https://...)`); bare brackets parse as references. In both 2.x and RFC 0001, `\` stays the escape character (`\\` for literal backslashes, `\_` for paired underscores in prose).
- **Escaping**: Escape literal underscores in prose as `\_` (which round-trips to `_` in JSON statement/argument text), and keep bare `[`, `]`, `<`, `>` out of prose sentences.
- **Excluded features**:
  - `{...}` data blocks are excluded: `@argdown/cli 2.0.0` turns `\_` inside `{...}` into `U+00A0` on JSON export, aborts on blank lines inside blocks, and silently orphans nodes on title typos.
  - `argdown.config.json` files are excluded: `@argdown/cli 2.0.0` exhibits an `isClosed: true` DOT export bug, untitled statements already appear in JSON/map output by default, and `render.py` compiles inside a temporary directory outside the workspace root.

## `argument-map` Renderer Contract

[`plugins/ida/skills/argument-map/scripts/render.py`](../../plugins/ida/skills/argument-map/scripts/render.py) compiles extracted Argdown inside a temporary directory via `argdown json` and continues reading optional `===` YAML frontmatter (`title`, `author`, `job`, and tag legend) for standalone visual canvases.

For top-down `<Rule>` / `<Step>` arguments, `@argdown/cli 2.0.0` emits `pcs: []`, `description: null`, the rule text in `members[0]["text"]`, and all incident edges in `relations[]`. Per-section **Warrant Blocks** therefore uphold three invariants:

1. **Section matching**: Include an argument in a filtered section when `a["section"] == filter_section`, when any `pcs` item belongs to `filter_section`, OR when any `relations[]` edge incident on the argument connects to a statement belonging to `filter_section`.
2. **Rule text fallback**: Read the warrant description from `a["description"]`, falling back to `a["members"][0]["text"]` (stripped of surrounding whitespace so empty `<+ <Step>` headers leave no blank lines) when `description` is `None` or empty.
3. **Premise and conclusion derivation**: When `a["pcs"]` is empty, derive premises from `relations[]` entries with `relationType == "support"` and `to == arg_name` (`from` titles), and conclusions from `relations[]` entries with `relationType == "support"` and `from == arg_name` (`to` titles).
