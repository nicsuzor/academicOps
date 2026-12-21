# Assemble Constructed Workflows Strictly From Template Files

## Context and Problem Statement

A 7-day workflow composition audit found 0 of 72 constructed workflows clean, with seven repeating structural gaps (non-exclusive across workflows) alongside telemetry blind spots: 97.2% inserted non-template instructions, 59.7% lifted rules from ordinary PKB notes instead of workflow templates, 41.7% showed composer ad-libbing (bloat over 300 words total or 150 words per step, metadata leakage, omitted `wf-orient`, or caller-injected gates), 38.9% hit template lookup or tier defects (silent zero-hit `type="workflow"` queries, over-broad `type="template"` queries returning all `work` documents, rejected `genre` filters, missed target-repo `.agents/templates/` files, and 22 orphaned stale files on distribution `main`), 34.7% added unrequested safety or review theatre, 32.5% bypassed the composer on non-composer surfaces, and 18.1% had crew parents self-execute `/reify` (accounting for 9 of 9 confirmed-unread template defects); 24.7% had telemetry blind spots. The decision covers framework plugin instructions and universal workflow templates, the distribution publish script, the PKB MCP server, the dispatch MCP server, deployment and OpenTelemetry collector configuration, and non-plugin surface initialization guidance. How should constructed workflows stay strictly assembled from real workflow template files across every authoring surface while fixing the lookup, publishing, dispatch-config, and telemetry defects that drive drift?

### Goal, Principles, and Classification

- **Goal**: Every constructed workflow is assembled strictly from actual workflow template files (precedence: target-repo `.agents/templates/*.md` > PKB `genre: template` > universal `plugins/crew/skills/library/workflows/*.md`) through `bayard`, with net-negative total instruction lines and deterministic plumbing defects fixed.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Agents judge; mechanisms deliver`, `Know before changing`, `Nothing certifies itself`, and `Current state only`.
- **Classification**: **Rule / Mechanism** (zero universal axiom changes under `plugins/crew/rules/`).
- **Enforcement check (`.agents/rules/enforcement-changes.md`)**: Lightest-first intervention justified by the 0 of 72 baseline. Clarify and net-subtract instructions first, add zero prose-parsing hooks and zero new universal axioms, and fix only deterministic plumbing bugs (template query filters, distribution branch pruning, branch configuration, HTTP `User-Agent`, and OpenTelemetry attribute promotion).
  - **Trigger**: Authoring-surface instructions, composer routing, MCP guides, and deterministic server/collector code paths.
  - **Surface**: Crew skills, agent personas, universal workflows, `SURFACE-INIT.md`, `specs/meta/doc-taxonomy.md`, `scripts/publish-dist-to-main.sh`, PKB MCP server, dispatch MCP server, and deployment/collector configs.
  - **Scope**: Workflow template lookup, composition, intake boundaries, distribution hygiene, and composition telemetry.

## Considered Options

- **Change nothing**: Leaves 0 of 72 clean compositions, silent-empty and over-broad template queries, 22 orphaned stale files on `main`, and repeated caller/composer drift in place.
- **Clarify or cut existing plugin instructions only**: Reduces local prose bloat in `plugins/crew/`, but leaves broken PKB `type`/`genre` filters, stale `.agents/` files on `main`, dispatch MCP boundary ambiguity, blank HTTP `User-Agent`, stale `default_branch` config entries, and telemetry blind spots unresolved.
- **Add mechanical hooks rejecting non-template task bodies**: Parses natural-language task bodies with heuristics or rigid syntax checks, violating `Agents judge; mechanisms deliver` and `.agents/rules/enforcement-changes.md` without repairing broken lookup tiers, routing bypasses, or missing spans.
- **Clarify and net-subtract instructions across every authoring surface while fixing deterministic lookup, publish, dispatch-config, and telemetry plumbing**: Addresses all seven structural gaps and the telemetry blind spot at their owning layers with net-negative instruction lines and zero prose-parsing hooks or new universal axioms.

## Decision Outcome

Chosen option: "Clarify and net-subtract instructions across every authoring surface while fixing deterministic lookup, publish, dispatch-config, and telemetry plumbing", because instruction edits alone cannot repair failing server filters, stale distribution branches, or dropped telemetry attributes, while mechanical prose rejection violates the framework's judgment boundary without fixing root causes.

Planned changes by layer:

- **Framework plugin instructions and publish script (this repository)**:
  - Net-negative updates aligning `plugins/crew/skills/reify/SKILL.md`, `plugins/crew/skills/library/SKILL.md`, `plugins/crew/skills/pull/SKILL.md`, `plugins/crew/skills/dump/SKILL.md`, and `plugins/crew/skills/q/SKILL.md` with template-only assembly, tier precedence, and non-composer boundaries.
  - Net-negative updates to `plugins/crew/agents/bayard.md`, `plugins/crew/agents/james.md`, `plugins/crew/agents/ida.agy.md`, and `plugins/crew/agents/pauli.md` so crew parents delegate composition to `bayard` rather than self-executing `/reify`, and `bayard` assembles strictly from read templates without ad-libbing, metadata leakage, or caller-injected gates.
  - Update `SURFACE-INIT.md` (removing deployment-only naming and stating the non-composer boundary) and `specs/meta/doc-taxonomy.md` (correcting the PKB template discriminator from `type: template` to `genre: template`).
  - Add universal `plugins/crew/skills/library/workflows/wf-orient.md`, and slim duplicated boilerplate, retired terms, and note-lifting references across universal `plugins/crew/skills/library/workflows/wf-*.md`.
  - Update `scripts/publish-dist-to-main.sh` to prune stale `.agents/` files on distribution `main`.
- **PKB MCP server**:
  - Fix template lookup filtering across `genre`, `project`, and `type` so valid queries return template nodes accurately instead of silent zero hits, rejected `genre` filters, or unrelated `work` documents.
  - Emit an OpenTelemetry span on `read_resource`.
  - Net-negative updates to `pkb://instructions` and `pkb://guides/{templates,task-graph,capture}`.
- **Dispatch MCP server and deployment/collector configs**:
  - Net-negative updates to `polecat://instructions` and `polecat://guides/dispatch` clarifying `code-pr` Stage 2 auto-minting and the intake-only boundary (prohibiting non-composer surfaces from writing `## Instructions`).
  - Fix blank HTTP `User-Agent` and stale `default_branch` config entries.
  - Promote `tool_input` to `input.value` on the OpenTelemetry Phoenix pipeline without introducing side effects on GCP-export fixes.
  - Align non-plugin surface initialization and dispatch instructions in private deployment configs.
- **Explicit limits acknowledged**:
  - External hosted web and mobile clients cannot export client-side OTLP spans.
  - External scheduled-routine UI prompts live outside git and cannot be edited through repository PRs; their drift is neutralized by prohibiting non-composer surfaces from authoring `## Instructions`.

### Delivery, Leakage, and Placement Review

- **Audience**: `bayard` (composer), crew parents and agents (`james`, `ida`, `pauli`), workers executing `/pull` and `/dump`, task capturers using `/q` and dispatch intake, template maintainers using `/library`, non-plugin surfaces reading `SURFACE-INIT.md` and MCP instructions/guides, and developers/auditors reading `specs/meta/doc-taxonomy.md` and this record.
- **Delivery**:
  - `plugins/crew/skills/{reify,library,pull,dump,q}/SKILL.md`, `plugins/crew/agents/{bayard,james,ida.agy,pauli}.md`, and `plugins/crew/skills/library/workflows/wf-*.md`: `inferred` pass-through via plugin build/install per `specs/decisions/0005-biodynamic-minimal-instructions.md` (not runtime-executed for this record). Directory listing on `origin/rc/v2` confirms `wf-orient.md` is not yet present (`observed`).
  - `scripts/publish-dist-to-main.sh`: file presence on `origin/rc/v2` is `observed`; pruning stale `.agents/` on `main` is `inferred` until implemented and run.
  - `SURFACE-INIT.md` and `specs/meta/doc-taxonomy.md`: `read` in full directly; external paste/sync of `SURFACE-INIT.md` into non-plugin surfaces is `inferred`.
  - PKB MCP (`pkb://instructions`, `pkb://guides/{templates,task-graph,capture}`) and dispatch MCP (`polecat://instructions`, `polecat://guides/dispatch`): `inferred` delivery via `InitializeResult.instructions` and `list_resources`/`read_resource` per `SURFACE-INIT.md` line 16 (servers live outside this repository).
  - Deployment configs (`default_branch`, HTTP `User-Agent`, non-plugin surface guidance) and OpenTelemetry collector pipeline (`tool_input` -> `input.value`): `inferred` (live deployment outside this repository; to be verified during implementation).
- **Leakage**:
  - Unexpected private-data leakage into public or non-audience surfaces: `None` (no private IDs, personal names, private repository names, hostnames, or deployment-only agent names belong in this repository, shipped plugins, `SURFACE-INIT.md`, or `specs/meta/doc-taxonomy.md`).
  - Intentional broad reach: `pkb://instructions` and `polecat://instructions` load on every MCP-connected session, including non-composer interactive and intake sessions (`inferred`), which is required to deliver the boundary prohibiting non-composer authoring of `## Instructions` without dumping composer-only mechanics into them.
- **Placement**:
  - Placing template-only composition mechanics inside `plugins/crew/rules/` would tax every startup session, including non-composing workers; keeping them in `reify`, `library`, `bayard.md`, and parent personas delivers them where decisions occur with minimal ambient weight.
  - Fixing only `bayard.md` misses parent self-execution, `/pull`/`/dump`/`/q`, and non-plugin MCP intake surfaces.
  - Fixing lookup filters, stale distribution pruning, HTTP `User-Agent`, `default_branch`, and OTel attribute promotion in prose fails silently because those defects originate in deterministic code and config.
  - Keeping `wf-orient.md` outside `plugins/crew/skills/library/workflows/` breaks universal fallback when higher tiers miss.
  - Putting composer internals inside `SURFACE-INIT.md` duplicates `reify` instead of stating the crisp non-composer intake boundary.

### Consequences

- Good, because constructed workflows draw strictly from actual template files across all three tiers with `bayard` as the single composition surface.
- Good, because deterministic filter, branch-pruning, config, HTTP header, and OpenTelemetry span/attribute fixes remove failure causes that prose cannot solve.
- Good, because net-negative edits reduce duplicated boilerplate, retired terms, and startup bloat across authoring surfaces.
- Bad, because enforcement of template fidelity remains judgment-based rather than mechanically blocked at task-write time, relying on clear instructions and periodic audits.
- Bad, because external hosted clients cannot emit client-side OTLP spans and external scheduled-routine UI prompts remain outside version control.
- Bad, because changes span this repository, the PKB MCP server, the dispatch MCP server, and private deployment/collector configs, requiring coordinated rollouts.

### What Would Show This Decision Wrong

A repeat 7-day workflow composition audit after rollout would falsify this decision if:

- Ordinary PKB note lifting persists near the 59.7% baseline or non-template instruction insertion stays high relative to the 97.2% baseline.
- Non-composer surfaces keep writing `## Instructions` (32.5% baseline) or crew parents keep self-executing `/reify` (18.1% baseline; 9 of 9 unread-template defects).
- Template lookups still hit silent zero-result `type="workflow"` queries, over-broad non-template hits, missed target-repo `.agents/templates/*.md` files, or orphaned stale `.agents/` files on `main` (38.9% baseline).
- Composer outputs keep exceeding step/total length expectations, leaking metadata, omitting `wf-orient`, or absorbing caller-injected gates (41.7% baseline), or unrequested safety/review theatre stays near 34.7%.
- Telemetry blind spots persist materially above the irreducible external-client floor (24.7% baseline).
- Total instruction line count across modified instruction files ends net-positive instead of net-negative.
