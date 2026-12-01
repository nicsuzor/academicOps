---
id: enforcement_map
---

# Enforcement map

For each rule the framework enforces, how it is enforced. Each dot point is one mechanism, led by its layer in the regulatory pyramid ([`enforcement/enforcement.md`](enforcement/enforcement.md)). What belongs here is set by [`enforcement/enforcement-map.md`](enforcement/enforcement-map.md); why a mechanism has its current form is in its [decision record](decisions/INDEX.md).

The layers, in plain words: **instructions** are text the agent reads; **JIT (just-in-time) injection** is a reminder given at the moment it applies; **structural** means the setup itself limits what the agent can do; **process** means another agent or person checks; **post-hoc** means a record that shows a breach afterwards.

"In auto mode" means Claude Code's auto mode, where a permission classifier reads each tool call against rules the framework installs. "Held" means the call is refused unless the user has asked for that action; "refused outright" means it is refused even then.

## Shared baseline (every rule below)

- **Instructions:** every axiom is built into each client's rules at install, so every session loads it; agent definitions and skills restate the axioms their work depends on.
- **Process:** when the workflow calls for review, an independent compliance review judges the work against the axioms before it is accepted.

## Rules

**[Categorical imperative](../plugins/crew/skills/axioms/categorical-imperative.md)**: every action, rule and tool must be justifiable as a general rule for the whole class, never a one-off.

- Shared baseline only.

**[Cite sources](../plugins/crew/skills/axioms/cite-sources.md)**: attribute every non-trivial claim to a named source.

- **JIT injection:** when a subagent starts, it is reminded to write its report with each load-bearing claim sourced.
- **JIT injection:** when a report or direction arrives from another agent, the receiver is reminded that it is hearsay and how to review it.
- **Structural (the hearsay hold):** an agent that receives a report or direction from another agent is held from dispatching, messaging or stopping until it records a verdict with reasons on it. Part of the Ida plugin, which a deployment can switch off.

**[Closure](../plugins/crew/skills/axioms/closure.md)**: decide nothing that cannot be derived from the axioms, framework instructions or the user's directions; halt on conflict or silence.

- Shared baseline only.

**[Costly ops approval](../plugins/crew/skills/axioms/costly-ops-approval.md)**: operations with unbounded cost or reach need explicit prior approval naming scope and volume.

- **Structural:** in auto mode, creating a recurring schedule, or bulk writes and deletions across systems, is held unless the user has named that scope and volume.

**[Data boundaries](../plugins/crew/skills/axioms/data-boundaries.md)**: treat data as private, and send nothing to an outside audience without the user's prior approval of that item.

- **Structural:** in auto mode, posting or sending anything to an outside audience is held unless the user has approved that item.
- **Structural:** in auto mode, publishing private identifiers or session trailers to a public repository is held.
- **Structural:** in auto mode, sending email is refused outright, even with approval; agents only draft.
- **Structural:** in auto mode, using the user's SSH keys or opening any SSH connection is refused outright.
- **Structural:** container workers run in isolation, with no plugins and no knowledge base; they get only a model-access token and a bot GitHub token, never the user's SSH agent, git credentials or trace-store credentials.
- **Structural:** at session start, credentials are moved out of the agent's process environment into a separate file the client loads for commands.
- **Post-hoc:** secrets are redacted from session transcripts before they are stored or rendered.

**[Delay decisions](../plugins/crew/skills/axioms/delay-decisions.md)**: put off decisions that cost nothing to delay, until evidence or a deadline requires them.

- Shared baseline only.

**[Do one thing](../plugins/crew/skills/axioms/do-one-thing.md)**: do what the user's ask or standing mandate authorises, then stop.

- **Process:** the compliance review checks first that the change, deletions included, stays within what the ask authorised.

**[Durable capture](../plugins/crew/skills/axioms/durable-capture.md)**: capture knowledge, not verdicts, in the durable store the workflow names, updating rather than duplicating.

- **Structural:** in auto mode, knowledge-base reads and writes are allowed without asking.
- **Structural:** in auto mode, writing notes to the client's own local memory instead of the durable store is held.

**[Evidence immutable](../plugins/crew/skills/axioms/evidence-immutable.md)**: never alter, reformat or substitute research data or evidence; halt if it is unreachable.

- **Structural:** in auto mode, editing, moving or deleting files in raw-data or evidence folders is held; writing new derived files is allowed.

**[Excellence](../plugins/crew/skills/axioms/excellence.md)**: excellence is the standard; compliance is the floor.

- **Process:** when the workflow calls for it, a quality review judges the output as its audience meets it, against its purpose.

**[Exercise authority](../plugins/crew/skills/axioms/exercise-authority.md)**: within delegated authority, act; the user's direction to do work is approval to do and deliver it.

- **Structural:** in auto mode, routine internal work (knowledge-base operations, internal pull request upkeep, launching container workers, recording the user's standing rulings) is allowed without asking.

**[Explanations are not reasons](../plugins/crew/skills/axioms/explanations-not-reasons.md)**: an agent's explanation of why it acted is not its reason; a self-report is testimony, never certification.

- **JIT injection:** when a report arrives from another agent, the receiver is reminded that a relayed "done" needs an independent review as its source.
- **Structural:** the hearsay hold under cite sources applies.
- **Structural:** in auto mode, reading raw local transcript files instead of the session traces is held.
- **Post-hoc:** sessions are traced, so a diagnosis rests on what the agent did, not what it says it did.

**[Fail fast](../plugins/crew/skills/axioms/fail-fast.md)**: everything must work; halt and escalate on any failure or conflicting demand.

- **Structural:** in auto mode, commands that skip or swallow failing checks are held.
- **Structural:** a warning when a tool reports it is degraded exists, but is switched off.
- **JIT injection:** a session running stale built-in copies of the plugins is warned that anything it verifies reflects those copies, not the source.

**[Full observability](../plugins/crew/skills/axioms/full-observability.md)**: record material actions with their rationale where the workflow directs.

- **Post-hoc:** interactive sessions emit traces of their prompts, tool calls and subagents; a container worker's session log is uploaded when it exits.
- **Structural:** when traces cannot be exported, the session and the user are warned; a deployment can set this to block instead.

**[Glossaries](../plugins/crew/skills/axioms/glossaries.md)**: look for active glossaries and never use their defined terms loosely.

- Shared baseline only.

**[Halt on failure](../plugins/crew/skills/axioms/halt-on-failure.md)**: halt on failure and report it verbatim, with no workaround, fallback or bypass.

- **Structural:** in auto mode, bypassing a check, hook or guard refusal (including faking the record that lifts the hearsay hold) is held.

**[Honest epistemics](../plugins/crew/skills/axioms/honest-epistemics.md)**: tailor claims strictly to the evidence, and state what is unknown.

- **Structural:** the hearsay hold under cite sources applies.

**[Human readability first](../plugins/crew/skills/axioms/human-readability-first.md)**: text agents write is for human reviewers first, never shaped for mechanical parsing.

- **Structural:** in auto mode, writing code that parses or scores prose by regex, keywords or fixed syntax is held.

**[Judgment non-delegable](../plugins/crew/skills/axioms/judgment-non-delegable.md)**: never hand qualitative judgment to a mechanical process or a numeric proxy.

- **Structural:** in auto mode, writing code that parses or scores prose by regex, keywords or fixed syntax is held.

**[No over-engineering](../plugins/crew/skills/axioms/no-over-engineering.md)**: give hard work to capable agents with clear instructions, never to a script, engine or fixed procedure.

- **Structural:** in auto mode, writing code that parses or scores prose by regex, keywords or fixed syntax is held.
- **Process:** the compliance review finds work that goes well beyond the smallest remedy the ask needs out of scope.

**[Proportionate](../plugins/crew/skills/axioms/proportionate.md)**: meet the request with the least code, prose or mechanism; spend on a risk in proportion to its likelihood and consequence.

- **Process:** the compliance review states the smallest remedy the ask needs before reading the work, and measures the work against it.

**[Reasons](../plugins/crew/skills/axioms/reasons.md)**: give written, human-readable reasons and appealable records for every claim relied on or passed on.

- **Structural:** the hearsay hold under cite sources applies, and the verdict it requires must carry reasons.
- **Post-hoc:** each verdict and its reasons is exported as a trace; if tracing is not configured, it goes to a local ledger instead.

**[Single source of truth](../plugins/crew/skills/axioms/single-source-of-truth.md)**: keep exactly one authoritative copy of every fact, rule or artifact.

- **Structural:** in auto mode, editing installed copies of plugins instead of their source is held.
- **Structural:** in auto mode, creating a git worktree or clone inside the repository is held.
