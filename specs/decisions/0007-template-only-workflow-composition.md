# Assemble Constructed Workflows Strictly From Template Files

## Context and Problem Statement

A 7-day workflow composition audit found 0 of 72 constructed workflows clean (`N=72`), alongside 5 manual recurring-template copies (`N=77` where stated). Across non-exclusive structural gaps, the `N=72` audit recorded 97.2% inserting non-template instructions, 59.7% lifting rules from ordinary PKB notes instead of workflow templates, 41.7% showing composer ad-libbing (bloat exceeding `plugins/crew/skills/reify/SKILL.md:31` sizing of `50-150` words atomic and `<=300` words composite; the audit flagged `>150` words for `## Instructions` total and `>300` words for pre-report task bodies, plus metadata leakage, omitted `wf-orient`, or caller-injected gates), 38.9% hitting template lookup or tier defects (silent zero-hit `type="workflow"` queries, over-broad `type="template"` queries returning all `work` documents, rejected `genre` filters, missed active target-repo `.agents/templates/` files in other repositories, and stale `.agents/` leftovers on distribution `main`, which carries 43 files including 22 under `.agents/templates/` while `origin/rc/v2` and `origin/dev` have no `.agents/templates/`), 34.7% adding unrequested safety or review theatre, and 18.1% having crew parents self-execute `/reify` (accounting for 9 of 9 confirmed-unread template defects among fully traced core sessions). Across `N=77` (including the 5 manual recurring-template copies), 32.5% bypassed the composer on non-composer surfaces and 24.7% had telemetry blind spots. The decision covers framework plugin instructions and universal workflow templates, the distribution publish script, the PKB MCP server, the dispatch MCP server, deployment and OpenTelemetry collector configuration, and non-plugin surface initialization guidance. How should constructed workflows stay strictly assembled from real workflow template files across every authoring surface while fixing the lookup, publishing, dispatch-config, and telemetry defects that drive drift?

### Goal, Principles, and Classification

- **Goal**: Every constructed workflow is assembled strictly from workflow records (`type: workflow`) in the single configured workflow store through `bayard` (the universal ones ship as seed files in `plugins/crew/skills/library/workflows/*.md`, which a deployment loads into that store; project-local workflow directories are not used), with net-negative total instruction lines across all in-scope instruction files (modified, added, and deleted/retired) and deterministic plumbing defects fixed.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Agents judge; mechanisms deliver`, `Know before changing`, `Nothing certifies itself`, and `Current state only`.
- **Classification**: **Rule / Mechanism** (zero universal axiom changes under `plugins/crew/rules/`).
- **Enforcement check (`.agents/rules/enforcement-changes.md`)**: Lightest-first intervention justified by the 0 of 72 baseline. Clarify and net-subtract instructions first, add zero prose-parsing hooks and zero new universal axioms, and fix only deterministic plumbing bugs (template query filters, distribution branch pruning, branch configuration, HTTP `User-Agent`, and OpenTelemetry attribute promotion).
  - **Trigger**: Authoring-surface instructions, composer routing, MCP guides, and deterministic server/collector code paths.
  - **Surface**: Crew skills, agent personas, universal workflows, `plugins/tools/skills/craft/references/workflow-templates.md`, `SURFACE-INIT.md`, `specs/meta/doc-taxonomy.md`, `scripts/publish-dist-to-main.sh`, PKB MCP server, dispatch MCP server, and deployment/collector configs (`plugins/crew/CORE.md` is owned separately).
  - **Scope**: Workflow template lookup, composition, intake boundaries, distribution hygiene, and composition telemetry.

## Considered Options

- **Change nothing**: Leaves 0 of 72 clean compositions, silent-empty and over-broad template queries, 43 stale `.agents/` files on distribution `main` (22 under `.agents/templates/`), and repeated caller/composer drift in place.
- **Clarify or cut existing plugin instructions only**: Reduces local prose bloat in `plugins/crew/`, but leaves broken PKB `type`/`genre` filters, stale `.agents/` files on `main`, dispatch MCP boundary ambiguity, blank HTTP `User-Agent`, stale `default_branch` config entries, and telemetry blind spots unresolved.
- **Add mechanical hooks rejecting non-template task bodies**: Parses natural-language task bodies with heuristics or rigid syntax checks, violating `Agents judge; mechanisms deliver` and `.agents/rules/enforcement-changes.md` without repairing broken lookup tiers, routing bypasses, or missing spans.
- **Clarify and net-subtract instructions across every authoring surface while fixing deterministic lookup, publish, dispatch-config, and telemetry plumbing**: Addresses all seven structural gaps and the telemetry blind spot at their owning layers (with companion PKB note cleanup handled separately) using net-negative instruction lines and zero prose-parsing hooks or new universal axioms.

## Decision Outcome

Chosen option: "Clarify and net-subtract instructions across every authoring surface while fixing deterministic lookup, publish, dispatch-config, and telemetry plumbing", because instruction edits alone cannot repair failing server filters, stale distribution branches, or dropped telemetry attributes, while mechanical prose rejection violates the framework's judgment boundary without fixing root causes.

Planned changes by layer:

- **Framework plugin instructions and publish script (this repository)**:
  - Net-negative updates aligning `plugins/crew/skills/reify/SKILL.md`, `plugins/crew/skills/library/SKILL.md`, `plugins/crew/skills/pull/SKILL.md`, `plugins/crew/skills/dump/SKILL.md`, and `plugins/crew/skills/q/SKILL.md` with template-only assembly, single-store lookup, and non-composer boundaries.
  - Net-negative updates to `plugins/crew/agents/bayard.md`, `plugins/crew/agents/james.md`, `plugins/ida/agents/ida.md`, and `plugins/crew/agents/pauli.md` so crew parents delegate composition to `bayard` rather than self-executing `/reify`, and `bayard` assembles strictly from read templates without ad-libbing, metadata leakage, or caller-injected gates.
  - Update `SURFACE-INIT.md` (removing deployment-only naming and stating the non-composer boundary), `specs/meta/doc-taxonomy.md:13` (stating that universal `type: workflow` records ship as seed files loaded into the single configured workflow store), and `plugins/tools/skills/craft/references/workflow-templates.md:3,10` (stating the single-store `type: workflow` discriminator and schema).
  - Add universal `plugins/crew/skills/library/workflows/wf-orient.md` (stripping any deployment- or user-specific naming), and slim duplicated boilerplate, retired terms, and note-lifting references across universal `plugins/crew/skills/library/workflows/wf-*.md`.
  - Delete `plugins/crew/skills/qualitative-review/SKILL.md` and carry its judgment standard in the review template (`plugins/crew/skills/library/workflows/wf-review.md`), so how a qualitative judgment is reached is stated in one template (owner direction, 2026-12-23). Personas and other templates name no particular review skill or template; the composer assembles a review proportionate to the stakes, which leaves room for a better-fitting substitute.
  - Update `scripts/publish-dist-to-main.sh:40-67` to prune stale `.agents/` leftovers on distribution `main` (distinguishing them from active target-repo `.agents/templates/` files in other repositories).
- **PKB MCP server**:
  - Fix template lookup filtering across `genre`, `project`, and `type` so valid queries return template nodes accurately instead of silent zero hits, rejected `genre` filters, or unrelated `work` documents.
  - Emit an OpenTelemetry span on `read_resource`.
  - Net-negative updates to `pkb://instructions` and `pkb://guides/{templates,task-graph,capture}`, explicitly dropping retired `pkb://guides/templates` wording that directs callers to instantiate templates via `claim_task` (in favor of pure CRUD/search).
- **Dispatch MCP server and deployment/collector configs**:
  - Net-negative updates to `polecat://instructions` and `polecat://guides/dispatch` clarifying `code-pr` Stage 2 auto-minting and the intake-only boundary (prohibiting non-composer surfaces from writing `## Instructions`).
  - Fix blank HTTP `User-Agent` and stale `default_branch` config entries.
  - Promote `tool_input` to `input.value` on the OpenTelemetry Phoenix pipeline without introducing side effects on existing collector exporters.
  - Align non-plugin surface initialization and dispatch instructions in private deployment configs.
- **Excluded companion workstreams and explicit limits**:
  - Removing unauthorized ordinary PKB how-to notes and relocating standing rulings belong to a companion PKB cleanup effort; repository and mechanism edits alone do not close existing note content.
  - `plugins/crew/CORE.md` is owned separately and excluded from this decision's edit set.
  - External hosted web and mobile clients cannot export client-side OTLP spans; closed-client missing `session_id`, missing creation spans, and server-side span payload truncation remain known telemetry limits.
  - External scheduled-routine UI prompts live outside git and cannot be edited through repository PRs; their drift is neutralized by prohibiting non-composer surfaces from authoring `## Instructions`.

### Delivery, Leakage, and Placement Review

- **Audience**: `bayard` (composer), crew parents and agents (`james`, `ida`, `pauli`), workers executing `/pull` and `/dump`, task capturers using `/q` and dispatch intake, template maintainers using `/library`, non-plugin surfaces reading `SURFACE-INIT.md` and MCP instructions/guides, and developers/auditors reading `specs/meta/doc-taxonomy.md` and this record.
- **Delivery**:
  - `plugins/crew/skills/{reify,library,pull,dump,q}/SKILL.md`, `plugins/crew/agents/{bayard,james,ida.agy,pauli}.md`, and `plugins/crew/skills/library/workflows/wf-*.md`: `inferred` pass-through via plugin build/install per `specs/decisions/0005-biodynamic-minimal-instructions.md` (not runtime-executed for this record). `plugins/crew/skills/reify/SKILL.md:31` and `plugins/tools/skills/craft/references/workflow-templates.md:3,14` were `read` directly; directory listing on `origin/rc/v2` confirms `wf-orient.md` is not yet present (`observed`).
  - `scripts/publish-dist-to-main.sh:40-67`: `read` directly and confirmed never to prune `.agents/`. `git ls-tree` confirms `origin/rc/v2` carries only `.agents/CORE.md`, `.agents/rules/enforcement-changes.md`, and `.agents/rules/tests-verify-behaviour.md` (no `.agents/templates/` on `origin/rc/v2` or `origin/dev`), while `origin/main` carries 43 stale `.agents/` files (`22` `.agents/templates/`, `12` `.agents/rules/`, `8` `.agents/skills/`, `1` `.agents/CORE.md`) (`observed`). Pruning behavior is `inferred` until implemented and run.
  - Legacy `ENFORCEMENT-MAP.md`: absent at both `ENFORCEMENT-MAP.md` and `specs/ENFORCEMENT-MAP.md` on `origin/rc/v2` (`observed`, retired).
  - `SURFACE-INIT.md` and `specs/meta/doc-taxonomy.md`: `read` in full directly; external paste/sync of `SURFACE-INIT.md` into non-plugin surfaces is `inferred`.
  - PKB MCP (`pkb://instructions`, `pkb://guides/{templates,task-graph,capture}`) and dispatch MCP (`polecat://instructions`, `polecat://guides/dispatch`): `inferred` delivery via `InitializeResult.instructions` and `list_resources`/`read_resource` per `SURFACE-INIT.md` line 16 (servers live outside this repository).
  - Deployment configs (`default_branch`, HTTP `User-Agent`, non-plugin surface guidance) and OpenTelemetry collector pipeline (`tool_input` -> `input.value`): `inferred` (live deployment outside this repository; to be verified during implementation).
- **Leakage**:
  - Unexpected private-data leakage into public or non-audience surfaces: `None` (no private IDs, personal names, private repository names, hostnames, or deployment-only agent names belong in this repository, shipped plugins, `SURFACE-INIT.md`, `specs/meta/doc-taxonomy.md`, or the new universal `plugins/crew/skills/library/workflows/wf-orient.md`, which must strip any deployment- or user-specific naming during implementation).
  - Intentional broad reach: `pkb://instructions` and `polecat://instructions` load on every MCP-connected session, including non-composer interactive and intake sessions (`inferred`), which is required to deliver the boundary prohibiting non-composer authoring of `## Instructions` without dumping composer-only mechanics into them.
- **Placement**:
  - Placing template-only composition mechanics inside `plugins/crew/rules/` would tax every startup session, including non-composing workers; keeping them in `reify`, `library`, `bayard.md`, and parent personas delivers them where decisions occur with minimal ambient weight.
  - Fixing only `bayard.md` misses parent self-execution, `/pull`/`/dump`/`/q`, and non-plugin MCP intake surfaces.
  - Fixing lookup filters, stale distribution pruning, HTTP `User-Agent`, `default_branch`, and OTel attribute promotion in prose fails silently because those defects originate in deterministic code and config.
  - Keeping `wf-orient.md` outside `plugins/crew/skills/library/workflows/` leaves deployments without its universal seed.
  - Putting composer internals inside `SURFACE-INIT.md` duplicates `reify` instead of stating the crisp non-composer intake boundary.

### Consequences

- Good, because constructed workflows draw strictly from workflow records in one store with `bayard` as the single composition surface.
- Good, because deterministic filter, branch-pruning, config, HTTP header, and OpenTelemetry span/attribute fixes remove failure causes that prose cannot solve.
- Good, because net-negative edits reduce duplicated boilerplate, retired terms, and startup bloat across authoring surfaces.
- Bad, because enforcement of template fidelity remains judgment-based rather than mechanically blocked at task-write time, relying on clear instructions and periodic audits.
- Bad, because external hosted clients cannot emit client-side OTLP spans, closed-client missing `session_id`/creation spans and server-side payload truncation remain limits, and external scheduled-routine UI prompts remain outside version control.
- Bad, because changes span this repository, the PKB MCP server, the dispatch MCP server, companion PKB note cleanup, and private deployment/collector configs, requiring coordinated rollouts.

### What Would Show This Decision Wrong

A repeat 7-day workflow composition audit after rollout would falsify this decision if:

- Ordinary PKB note lifting persists near the 59.7% baseline (`N=72`) or non-template instruction insertion stays high relative to the 97.2% baseline (`N=72`).
- Non-composer surfaces keep writing `## Instructions` (32.5% baseline, `N=77`) or crew parents keep self-executing `/reify` (18.1% baseline, `N=72`; 9 of 9 confirmed-unread template defects among fully traced core sessions).
- Template lookups still hit silent zero-result `type="workflow"` queries, over-broad non-template hits, missed active target-repo `.agents/templates/*.md` files in other repositories, or stale `.agents/` leftovers on distribution `main` (38.9% baseline, `N=72`).
- Composer outputs keep exceeding `plugins/crew/skills/reify/SKILL.md:31` sizing (`50-150` words atomic, `<=300` words composite; audit flags `>150` words in `## Instructions` and `>300` words pre-report), leaking metadata, omitting `wf-orient`, or absorbing caller-injected gates (41.7% baseline, `N=72`), or unrequested safety/review theatre stays near 34.7% (`N=72`).
- Telemetry blind spots persist materially above the irreducible external-client, closed-client, and truncation floor (24.7% baseline, `N=77`).
- Total instruction line count across all in-scope instruction files (modified, added including universal `plugins/crew/skills/library/workflows/wf-orient.md`, and deleted/retired) ends net-positive instead of net-negative.

### 2026-12-26 Amendment: Align Workflow Retirement and `alias` Rules With the Workflow Store's Current Frontmatter Rule (Accepted and Built)

**Implementation status**: **Accepted and built** after independent Step 6 alignment and axiom review of `d3a15e6b8` returned **`PASS`** (PR #3962 `#issuecomment-8086697931`; pending Step 10 post-build review). Built across `plugins/crew/skills/library/SKILL.md:25` and `plugins/tools/skills/craft/references/workflow-templates.md:18` (with `specs/README.md:18` synced; zero edits to `plugins/crew/rules/**`).

- **Context and problem**: `plugins/crew/skills/library/SKILL.md:25` (`On retire`) instructs callers to `"confirm no governing tasks remain, remove the workflow, and fold its id into the replacement's alias"`, and `plugins/tools/skills/craft/references/workflow-templates.md:18` states `"(using alias only for retired slugs)"`. Both directly contradict the configured knowledge-base server's current workflow-template guide (`pkb://guides/templates`, `Fields`: `"alias (alternative lookup names, not record ids)"` and `Retire`: `"confirm no open task needs it, point every link to its id at the replacement template, then delete it"`, `read` directly). In addition, `library/SKILL.md:25`'s `"confirm no governing tasks remain"` is narrower than `"confirm no open task needs it"` (which covers any open task referencing or depending on the workflow), and three pre-existing shipped universal workflow seeds (`plugins/crew/skills/library/workflows/wf-reconcile.md:5`, `wf-review.md:5`, `wf-dispatch.md:5`) still carry legacy retired-slug `alias:` entries (`wf-queue-sweep`, `wf-dialectical-review`, `wf-rbg`, `wf-dispatch-queue`).
- **Goal, principles, and classification**: Align `plugins/crew/skills/library/SKILL.md:25` and `plugins/tools/skills/craft/references/workflow-templates.md:18` with `pkb://guides/templates` so retiring a workflow checks that no open task needs it, repoints every link to its ID at the replacement workflow, keeps retired record IDs out of `alias` (reserving `alias` strictly for alternative lookup names other than record IDs), and deletes the retired workflow (updating or removing its repository seed file under `workflows/` when retiring a universal workflow per `library/SKILL.md:14`). Pre-existing legacy `alias:` entries on `wf-reconcile.md:5`, `wf-review.md:5`, and `wf-dispatch.md:5` remain untouched in this pass so live deployments whose inbound links have not yet been repointed do not break silently (`Know before changing`). Serves `Single Source of Truth`, `Simple wins`, `Know before changing`, and `Current state only`. Classification: **`rule`** (`specs/FRAMEWORK-CHANGE.md:20-25`, reverses the retirement `alias`-folding instruction across `library/SKILL.md:25` and `workflow-templates.md:18` and widens the open-task check). Zero edits to `plugins/crew/rules/**`.
- **Considered options**:
  - **Option 1: Change nothing.** Keeps direct contradictions between `library/SKILL.md:25` / `workflow-templates.md:18` and `pkb://guides/templates`. Rejected.
  - **Option 2: Update `plugins/crew/skills/library/SKILL.md:25` alone.** Leaves `plugins/tools/skills/craft/references/workflow-templates.md:18` (`using alias only for retired slugs`) directly contradicting `library/SKILL.md:25` inside this repository. Rejected.
  - **Option 3: Update both `plugins/crew/skills/library/SKILL.md:25` and `plugins/tools/skills/craft/references/workflow-templates.md:18` together while documenting the three pre-existing seed `alias:` entries as bounded migration leftovers (chosen).**
    - `plugins/crew/skills/library/SKILL.md:25` (`On retire`): `"On retire, confirm no open task needs it, repoint every link to its id at the replacement workflow, keep retired record ids out of alias (alias holds alternative lookup names, never retired record ids), and delete the workflow (updating or removing its seed file under workflows/ when retiring a universal workflow)."`
    - `plugins/tools/skills/craft/references/workflow-templates.md:18`: replace `"(using alias only for retired slugs)"` with `"(using alias only for alternative lookup names, never retired record IDs)"`.
  - **Option 4: Also delete the legacy `alias:` lines from `wf-{reconcile,review,dispatch}.md` immediately.** Rejected here because inbound links in live deployments outside this workspace cannot be verified repointed from this repository alone (`Know before changing`).
- **Decision outcome (accepted and built)**: Choose **Option 3**. Synced `plugins/crew/skills/library/SKILL.md:25`, `plugins/tools/skills/craft/references/workflow-templates.md:18`, and `specs/README.md:18`; left the three legacy seed `alias:` lines (`wf-reconcile.md:5`, `wf-review.md:5`, `wf-dispatch.md:5`) until deployments verify zero remaining inbound links.
- **Enforcement review (`.agents/rules/enforcement-changes.md`, Step 4)**:
  - _Trigger_: Retiring a workflow via `/library` or authoring/reviewing workflow templates under `/craft`.
  - _Surface_: `plugins/crew/skills/library/SKILL.md:25` and `plugins/tools/skills/craft/references/workflow-templates.md:18`. Zero hooks, zero code changes, zero universal axiom edits, zero new cross-plugin/MCP references (functional wording per ADR 0015).
  - _Scope_: Workflow-store frontmatter and retirement process hygiene only (never domain workflow substance).
  - _Lightest-first justification & cited failure pattern_: Instruction alignment directly fixes the observed contradiction between `library/SKILL.md:25` / `workflow-templates.md:18` and `pkb://guides/templates` (`Fields` and `Retire`, `read` directly).
- **Delivery, leakage, and placement (Step 5)**:
  - _Enforcement map_: Checked `specs/enforcement/`; no separate deployment enforcement map exists here.
  - _Audience_: `bayard` running `/library` and authors/reviewers loading `/craft` (`workflow-templates.md`).
  - _Delivery_: `plugins/crew/skills/library/SKILL.md` (`read`) -> `dist/crew-{claude,agy,openclaw}/skills/library/SKILL.md`, `dist/cowork/crew/`, `dist/openclaw/crew/`, and `dist/plugins/crew/` (`build/build.py:317-320`, `build/marketplace.py:135-156,173-251`); `plugins/tools/skills/craft/references/workflow-templates.md` (`read`) -> `dist/tools-{claude,agy,openclaw}/skills/craft/references/workflow-templates.md`, `dist/cowork/tools/`, `dist/openclaw/tools/`, and `dist/plugins/tools/`. Post-build runtime effect across all clients is `inferred` until live verification.
  - _Leakage_: None outside `/library` and `/craft` template authoring; zero private repository names or IDs.
  - _Placement_: Fixing both `library/SKILL.md:25` and `workflow-templates.md:18` removes the contradiction at both in-repo sources simultaneously.
- **Consequences & what would show this wrong**: Good -- brings `academicOps` into exact alignment with `pkb://guides/templates` without breaking live links to legacy seed slugs. Bad -- the three pre-existing legacy `alias:` lines in `wf-{reconcile,review,dispatch}.md` stay as documented migration leftovers until live deployment links are repointed. Wrong if callers still fold retired workflow record IDs into `alias` or retire workflows while open tasks still depend on them.

## History

- **2026-12-26 (Step 6 PASS & built)**: Independent Step 6 review of `d3a15e6b8` returned **`PASS`** (PR #3962 `#issuecomment-8086697931`). Built Option 3 across `plugins/crew/skills/library/SKILL.md:25` (folding in `(if replaced)`) and `plugins/tools/skills/craft/references/workflow-templates.md:18` (clarifying frontmatter `alias` field cleanly), synced `specs/README.md:18`, and left the three pre-existing seed `alias:` entries (`wf-reconcile.md:5`, `wf-review.md:5`, `wf-dispatch.md:5`) as documented migration leftovers. Awaits Step 10 post-build review.
