---
title: What the Enforcement Map Holds
status: ready
---

# What the Enforcement Map Holds

The enforcement map ([`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md)) is one short page that tells a reader, for each rule the framework enforces, how it is enforced and where it leaks. It is one table, a row per rule, with three columns: the rule; how it is enforced, one line per mechanism, each a plain description of one mechanism as an abstract workflow (what sets it off, what happens, and what that stops or shows); and leakage. It is a cross-reference showing what kind of enforcement applies to each rule, not a summary of specs or workflows and not an index of files (Nic, by Telegram, date not recorded; and Claude project chat, 2026-12-01). The leakage column records whether a rule reaches sessions it is not meant for (Nic, Claude project chat, 2026-12-02: "i want a new column here (and in aops, put a thread on it) that evaluates leakage. in this case, a thread would get a rule that should only apply to coordinators. that's a bad thing.").

## User stories

### US-1 See how each rule is enforced

As a framework designer, reviewer or auditor, I want to see for each rule what actually holds agents to it, so that I can judge whether the enforcement is proportionate and where it is missing, without reading code or narrative specs.

- **AC-1.1** Given a rule on the map, when a reader looks at it, then they see the rule's name linked to its axiom, one sentence stating what it requires, a line for each mechanism beyond the shared baseline, and its leakage.
- **AC-1.2** Given a mechanism, when it is described, then its line starts with the name of its kind in the regulatory pyramid ([`enforcement.md`](enforcement.md)) and describes in one plain sentence what happens, with no file path, line number, hook, function or tool name, and no force-grade keyword.
- **AC-1.3** Given a mechanism that exists but is switched off, or whose current state no record shows, when it is listed, then its line says so in plain words.
- **AC-1.4** Given a rule on the map, when a reader looks at its leakage, then they see either "None", meaning every session the rule and its mechanisms reach is one it is meant for, or each kind of session it reaches outside its audience with the path that carries it there. A rule that tells the wrong session to skip it still leaks, and is marked "self-scoped". Leakage covers delivery only; whether the rule is obeyed is the enforcement column's subject.

### US-2 Keep the map short and about rules

As a maintainer, I want the map to hold only the framework's rules and the mechanisms behind them, so that it never grows back into a list of files, changes or workflow details.

- **AC-2.1** Given a candidate entry that is a repository-local rule, a feature spec, a workflow or a workflow step, when it is considered, then it is left off. The only framework rule about workflows is that agents follow the workflows they are given.
- **AC-2.2** Given any change to a mechanism, when the map is updated, then the map states the mechanism as it now is; why it changed, and what it was before, go in that mechanism's decision record, never on the map.
- **AC-2.3** Given any rule entry, when it is read, then it fits in a few lines: one sentence for the rule, at most one line per mechanism, and one or two sentences of leakage.

## Design

### 1. Which rules appear

The rules on the map are the framework's axioms ([`plugins/crew/skills/axioms/`](../../plugins/crew/skills/axioms/)), every one of them, because they are the hard rules the framework exists to enforce and they bind agents in any project. Nothing else earns an entry: not repository-local rules (`.agents/rules/`), not subsystem specs, not workflows or skills, and not individual instructions. A mechanism that serves a more specific rule derived from an axiom (for example, refusing to send email serves the data-boundaries axiom) is listed under that axiom.

### 2. The shared baseline

Mechanisms that apply to every axiom alike are stated once, at the top of the map, and not repeated per rule. A rule whose only enforcement is the shared baseline says so in one line.

### 3. How a mechanism is described

- **Kind first.** Each mechanism's line begins with one of the six short names of the kinds of mechanism in the regulatory pyramid: doctrine only, instructions, JIT injection, structural, process, post-hoc.
- **An abstract workflow, in plain words.** What sets it off, what happens, what it stops or shows. For example: "Structural: in auto mode, sending anything to an outside audience is held until the user approves that item."
- **No locations or internal names.** No file paths, line numbers, hook or function names, tool names, or the force-grade keywords. Where a mechanism lives is found from its decision record or spec, not the map.
- **No history.** No dates, change notes or evidence. Those belong to the mechanism's decision record ([`specs/decisions/`](../decisions/INDEX.md)).
- **State, not aspiration.** Only mechanisms that exist are listed. One that exists but is switched off says "switched off"; one that is part of a plugin a deployment can disable says which plugin; one whose current state no record shows says that, rather than guessing.

### 4. How leakage is assessed

- **Audience first.** A rule's audience is the sessions it is written for: for an axiom, every agent, with any line meant for one role (delegator, reviewer, the user-facing agent) written as a condition so it binds only whoever is in that position.
- **Every path counts.** A leak is a rule or mechanism reaching a session outside that audience, by any path: instructions loaded at start, reminders, hooks, classifier rules. The cell names the kind of session (main session, subagent, container worker, a session in another project) and the path in plain words, with no file or function names.
- **Unknowns are said.** Where a session's reach cannot be established, the cell says "unknown" and why. An inference is marked as one.
- **Not a fix list.** The column records leaks as they are; a fix is a mechanism change and follows the escalation rules in [`enforcement.md`](enforcement.md).

The map stays readable in one sitting: one short sentence per rule, one line per mechanism, a short leakage cell. A mechanism that needs more explanation has a spec or decision record, and the map does not restate it.
