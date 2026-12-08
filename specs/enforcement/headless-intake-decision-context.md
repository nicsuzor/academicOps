# Headless Intake Decision Recording and Context

## Context and Problem Statement

In `v1.18.1-beta.3` (`d7fe7877d`) and `refactor/slim` (`96ef979c6`), [`plugins/crew/skills/q/SKILL.md`](../../plugins/crew/skills/q/SKILL.md) §4 defines a four-way obligation gate (`noise`, `reference`, `opportunity`, `action`) and full-source inspection for headless intake. In deployment PKB templates, capture-sweep already logs one-line dispositions and brief strategic-fit rationales, and email-sweep Module C includes strategic fit on `opportunity` tasks, while per-mailbox email templates run inline without invoking `/q`. Across email-reading workflows, there is no uniform requirement to record an explicit per-candidate disposition (`task added`, `existing task updated`, or `no task` with a one-line reason), nor to equip added `opportunity` decision tasks with PKB-grounded plan fit, sourced people context, and a sourced quality judgement with a recommendation.

How should headless intake workflows record per-candidate dispositions and prepare decision context across all mailboxes and capture sources?

## Classification and Enforcement Level

- **Class:** Rule (adds mandatory behavioral obligations to headless intake instructions without altering axioms).
- **Enforcement level:** Instructions only ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md)). Judging plan fit, people context, and opportunity quality requires qualitative agent judgment; no hooks, scripts, or mechanical checks are warranted.
- **Template gaps on `refactor/slim`:** The missing ADR, enforcement, and enforcement-map specs referenced in the framework-change workflow do not exist on this branch. This record follows [`plugins/tools/skills/madr/SKILL.md`](../../plugins/tools/skills/madr/SKILL.md), [`specs/meta/doc-taxonomy.md`](../meta/doc-taxonomy.md), and [`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md) (affecting Steps 3-5 and 10), documenting delivery and leakage inline below with no separate map file to update.

## Considered Options

- **Option 1: Change nothing.** Leave `plugins/crew/skills/q/SKILL.md` §4 and deployment templates as-is. Rejected: email workflows can drop or skip candidates without a recorded disposition, and `opportunity` tasks omit people context and quality judgement.
- **Option 2: Clarify and extend deployment PKB templates or notes only.** Rejected: duplicates and fragments the four-way gate already owned by `plugins/crew/skills/q/SKILL.md` §4, misses non-PKB deployments, and puts rules in PKB notes rather than core intake instructions.
- **Option 3: Clarify `plugins/crew/skills/q/SKILL.md` §4 and cut duplicated gate prose from deployment templates.** Extend `plugins/crew/skills/q/SKILL.md` §4 with: (a) an explicit per-candidate disposition (`task added`, `existing task updated`, or `no task` with a one-line reason) returned in workflow output, and (b) required decision context on `opportunity` tasks (plan fit citing PKB goals/targets, sourced people context from PKB and source, and a sourced quality judgement with a `[Recommended]` option), keeping `status: "review"`, `assignee: "user"`, `classification: "opportunity"` per [`plugins/crew/skills/library/workflows/wf-reconcile.md`](../../plugins/crew/skills/library/workflows/wf-reconcile.md). Cut restated four-way gate prose from all deployment email and capture templates and point their runners and custodians to `/q` §4.

## Decision Outcome

Chosen option: **"Option 3: Clarify `plugins/crew/skills/q/SKILL.md` §4 and cut duplicated gate prose from deployment templates"**, because it places core intake process rules in `crew` while keeping mailbox mechanics in workflows ([`specs/VISION.md`](../VISION.md) Principles 2-5, 10).

### Data-Boundaries and Proportionality Guardrails

- **External lookups:** Scrub private email contents, PKB notes, and personal identifiers from any external web search queries for people or venue/opportunity quality.
- **Private storage and drafts:** Keep `plugins/crew/skills/q/SKILL.md` generic; store all decision context in the private PKB, and keep email replies as internal `Drafts` only (never auto-sent).
- **Proportionate depth:** Scale lookup effort to stakes; obvious boilerplate, automated notices, and unsolicited template outreach receive zero web lookups.

### Delivery and Leakage

- **Audience:** Agents and sweep runners executing headless email or capture intake in `crew`-equipped deployments.
- **Delivery paths:**
  - `[read]` [`build/build.py`](../../build/build.py) stages `plugins/crew/skills/q/SKILL.md` into client-specific plugin bundles (`crew-claude`, `crew-agy`, `crew-openclaw`) installed via [`Makefile`](../../Makefile) and [`build/install.py`](../../build/install.py); deployed containers and clients receive updates on rebuild/release ([`specs/polecat/polecat-system.md`](../polecat/polecat-system.md)).
  - `[read]` [`specs/agents/startup-core-routing.md`](../agents/startup-core-routing.md) and [`plugins/crew/CORE.md`](../../plugins/crew/CORE.md) inject `CORE.md` and axioms at `SessionStart`, not skill bodies. [`plugins/crew/agents/pauli.md`](../../plugins/crew/agents/pauli.md) references `crew:q`, whereas [`plugins/crew/agents/james.md`](../../plugins/crew/agents/james.md) does not; therefore, every deployment email and capture template must explicitly instruct its runner and custodian to load and apply `/q` §4.
- **Leakage:** Skill frontmatter loads in all `crew` sessions, and the full `SKILL.md` loads into interactive `/q` invocations across all `crew` deployments (self-scoped by the `## 4. Headless Intake` heading, not zero leakage), requiring generic wording ([`specs/meta/doc-taxonomy.md`](../meta/doc-taxonomy.md)).
- **Placement comparison:** A shared PKB email template misses mobile capture and non-PKB deployments; a PKB knowledge note violates the separation between knowledge notes and executable rules and covers email only; `CORE.md` or a base task template leaks headless-intake rules into every non-intake session.

### Consequences

- Good, because every candidate email/capture receives an auditable disposition in workflow output, and every `opportunity` task equips the user to decide without re-reading raw mail.
- Bad, because substantive `opportunity` candidates require bounded PKB and public lookups before surfacing.
- **What would show this wrong:** Email or capture sweeps continue creating `opportunity` tasks missing plan fit, people context, or quality judgement, or omit per-candidate dispositions after templates point to `/q` §4.
