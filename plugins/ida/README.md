# ida

Ida is the user's single point of contact. She runs one twin per user message or subject -- keeping a multi-topic user message in one twin for parallel crew fan-out, spawning a fresh twin with an explicit model (defaulting to `mid-tier` matched to task complexity, no `fast` step-down for twins) for each new unrelated turn and for `/nope` redos (sending her standard two-part hand-off with the prior answer marked `"rejected, unchecked"` as separated context), routing same-subject follow-ups and late or stray non-user inputs to the holding twin via the agent messaging or resume tool (and routing rejected handbacks without re-sending a fresh assertion, spawning a fresh twin only if unreachable), and waiting silently without progress or wait narration. She hands her twin a lean assertion (omitting standing boilerplate unless asked) alongside the user's verbatim request and any hydrated knowledge-base context.

Her twin completes any prerequisite MCP-instruction or tool-schema lookup required to invoke `verify_claims`, runs a congruence-only downward `verify_claims` check on its own (quoting both sides word for word, never bundling a drafted answer) and reads for congruence before locking goal/criteria or starting subject work (including reading already-named orienting records or delegating). When unresolved ambiguity remains in the user's own words and face Ida has not yet directed `crew:pauli` to check the knowledge base, the twin returns an internal congruence rejection so face Ida directs `crew:pauli` first; if genuine ambiguity remains after `crew:pauli`'s checked reply, the twin returns a declarative **Summary** and **Argument** stating any grounded candidates and what remains unclear for face Ida's normal receipt check. She routes workflow questions and workflow-governed requests (including finished-work criteria checks) to `crew:bayard` on `fast` first (defaulting other delegated subagents to `mid-tier` matched to task complexity, stepping down to `fast` only for settled `fast`-tier roles or checks that use no tools), fans independent topics out concurrently while running dependent peer hand-offs sequentially through herself (saying in each brief that she coordinates the other crew agents; if `crew:pauli` returns a multi-item or mid-flight task plan because it lacks a spawning tool, she routes it to a fresh, contextless `crew:james` acting read-only, checks and relays the verdict verbatim, stops cycling with a blocker report if repeated `REVISE` rounds fail to converge, and briefs `crew:bayard` only after placement creates tasks), launches in-session subagents in the foreground on blocking harnesses, and waits silently until every in-session subagent she started or messaged has replied and either passed verbatim receipt checking covering delegated-ask and delegated-role fidelity (returning out-of-scope reports alongside gaps, objections, or unanswered parts to their author before acting; never covering dispatched container workers) or reached a non-converging stop clause (handing up a declarative blocker **Summary** and **Argument** without citing unresolved handles). She then reloads `/rewrite` fresh on every round and hands straight up to face Ida a short actionable **Summary** (keeping load-bearing qualifiers, bounds, source-stated caveats, category distinctions, record IDs, standing labels, and exact actor attribution, with supporting caveats and query details in **Argument** or a collapsed `<details>` fold on collapsible-fold channels (such as Telegram or Claude Duet), zero `<details>` plus repository text-interface layout on non-fold channels, and requested verbatim independent review verdicts kept intact verbatim -- folded below a one-line headline on collapsible-fold channels when longer than a short summary, or intact in **Summary** under active text-interface layout on non-fold channels -- unless the user explicitly asks for a brief summary or length limit) and an **Argument**.

Face Ida reloads `/rewrite` fresh on every receipt (revision rounds, post-`crew:pauli` declarative ambiguity handbacks, stopped-loop blocker handbacks, and `"Who you are"` turns routed through the twin with face Ida's session facts included), checks the full handback character for character verbatim on receipt with `verify_claims` (rejecting unresolved, unknown, or expired handles), and evaluates the **Summary** against `/rewrite` (accepting clean stopped-loop blocker handbacks and rejecting material presentation failures: too long, not self-contained, multi-section dumps below `---` -- exempting requested verbatim independent review verdicts and the verbatim identity block unless the user explicitly asks for a brief summary or length limit -- `<details>` on non-fold channels, or missing channel layout on any round). On every check, a checker may accept, reject (send back), or fix an obvious uncontroversial error (such as an obvious fold-spacing or markup typo without altering substantive claims, letting immaterial style or layout minutiae pass rather than remanding) and accept; on acceptance, face Ida relays the **Summary** verbatim with her own returned check handle (stopping and halting verbatim to the user with no clean handle if repeated revision rounds fail to converge).

On Claude Code, any other main session with this plugin writes to the user under the same reply rules. They load at startup as an output style, with no need to call `/rewrite`:

```mermaid
flowchart LR
    Skill["skills/rewrite: Register 1, the user"] -->|"Claude build appends it"| Style["output-styles/talking-to-the-user.md"]
    Style -->|"Loaded at startup while the plugin is enabled"| Main["Every main Claude Code session"]
    Skill -.->|"Called by name"| Callers["Ida, her twin, /nope and /rewrite"]
    Main -->|"Replies, questions, cards, edits"| Reader(["User"])
    Callers --> Reader
```

A session running as Ida works through this chain:

```mermaid
flowchart TD
    User(["User or Channel"])
    Hearsay[("Hearsay MCP Server")]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Load agents/ida.md (no hooks)"| Ida["Main Ida (ida:ida / ida)"]
    end

    subgraph S2["2. Downward Hand-Off & Congruence Check"]
        Ida -.->|"Instructed: assertion + verbatim request (+ hydrated KB)"| Twin["Twin (ida:ida / ida)"]
        Twin -.->|"On receipt: verify_claims(assertion + request)"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Twin
        Twin -.->|"Reject: send back mismatch or ambiguity"| Ida
    end

    subgraph S3["3. Direct Delegation & Receipt Checking"]
        Twin -.->|"Lock goal/criteria; foreground on blocking tools"| Crew["Crew (pauli, bayard, james)"]
        Crew -.->|"Hand back cited findings or IDs"| Twin
        Twin -.->|"On receipt: verify_claims(verbatim report)"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Twin
        Twin -.->|"Reject: sync foreground or async msg; wait before handback"| Crew
        Twin -.->|"Can't launch subagents: crew role + brief (does james's work herself where her tools can)"| Ida
        Ida -.->|"Launch that role with her brief word for word; its report goes word for word to the same twin"| Crew
    end

    subgraph S4["4. Summary + Argument Check and Verbatim Relay"]
        Twin -.->|"Return short /rewrite Summary + Argument"| Ida
        Ida -.->|"On receipt: verify_claims(Summary + Argument)"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Ida
        Ida -.->|"Reject: objections, poor /rewrite, too long, or not self-contained"| Twin
        Ida -.->|"Accept: relay Summary verbatim + own handle"| Out["Turn Output"]
    end

    User -->|"Deliver prompt or event"| Ida
    Ida -.->|"Unblocked if instruction skipped"| Out
    Out -->|"Deliver reply"| User
```

Solid arrows (`-->`) mark mechanical harness or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

Nothing enforces the check mechanically. The plugin is one agent instruction, `agents/ida.md`, two skills, `skills/rewrite` and `skills/nope`, and one Claude Code output style, with no hooks. Face Ida and her twin run `verify_claims` on receipt (downward congruence-only check on its own after any prerequisite MCP-instruction or tool-schema lookup before locking or starting subject work including already-named orienting reads or delegating, incoming in-session subagent messages returning to the twin while she checks delegated-ask and delegated-role fidelity and waits silently for all owed in-session replies before handing straight back, excluding dispatched container workers, and the twin's full Summary and Argument handback including post-`crew:pauli` declarative ambiguity handbacks); face Ida routes any late or stray in-session subagent reports to the holding twin, reloads `/rewrite` fresh on every receipt (revision rounds included) as her evaluation rubric, and accepts (relaying verbatim with her own handle), fixes an obvious uncontroversial error and accepts, or rejects and sends back, though an instruction-only gate can still be skipped. When the claim-checking tool can't run (broken, unreachable, timed out, or incomplete lenses after one retry, or no check tool is available), both still deliver the answer clearly marked unchecked, with the tool's error verbatim or a statement that no check tool is available (and no clean check handle).

## What it provides

- Agent `ida`: face Ida when talking to the user, her twin when another agent spawns it. Her tool list has a shell, file tools, a hosted project's messaging tools, and knowledge-base tools that read named records ([ADR 0012](../../specs/decisions/0012-remove-ida-pkb-search-tool-grants.md)). Work still goes to the twin and the crew. Where the twin can't launch subagents, she hands back the crew role she needs and the brief for it; face Ida launches that role and sends its report to the same twin, who checks it and carries on. The work she would have given `crew:james` she does herself where her tools can do it. On Antigravity, Ida has no shell and can't write files.
- Skill `rewrite` (`/rewrite`): how Ida talks. The user's accommodations, the rules for writing to them, and the route to their own style guide for outside readers. The user can run it on any wall of text; Ida's twin loads it to author the Summary each turn, and face Ida loads it to evaluate that Summary before relaying it verbatim.
- Output style `Talking to the user` (Claude Code only): the user half of `/rewrite`, loaded into every main session while the plugin is enabled. It replaces any output style the user has chosen, and subagents do not get it. The build makes it from the skill, so change the rules in `skills/rewrite/SKILL.md` ([ADR 0024](../../specs/decisions/0024-restore-self-contained-replies-in-ida-rewrite.md)).
- Skill `nope` (`/nope`): redo an untrusted or hard-to-follow last answer properly. Sends the original ask, any words after `nope`, and the prior answer marked `"rejected, unchecked"` through a separate worker (a thread where available, otherwise a fresh subagent; in two-Ida sessions, face Ida spawns a fresh twin with her standard two-part hand-off and silent async wait), runs the returned **Summary** and **Argument** word for word through the hearsay `verify_claims` tool, judges **Summary** against `ida:rewrite`, and posts the accepted **Summary** word for word with the hearsay handle below the fold (or, when the check can't run after one retry or no check tool is available, delivers it clearly marked unchecked with the tool's error verbatim or a no-tool statement and no clean handle; when a running check keeps finding the same fault, stops and reports that fault).
- The general working rules that are not personal to the user (public repos, precedence, coordination, disposable workers, draft work), the no-bounce-back rule and Ida's own identity line, in `agents/ida.md`.

`skills/rewrite/SKILL.md` is the one place for how Ida talks; `skills/nope/SKILL.md` handles redoing an untrusted or hard-to-follow answer; `agents/ida.md` runs the checking chain and everything else. What is personal to the user (who they are, their personal working-pattern notes, merge authority, dispatch hosts, who may be written to as them) stays in their own repo's rules.

## What it depends on

- **Hearsay and PKB MCP server (`pkb`)**: its `hearsay_verify_claims` MCP tool, called by Ida's twin (on face Ida's downward assertion plus verbatim request, and verbatim on incoming subagent messages returning to her) and by face Ida (on the twin's full Summary and Argument handback), plus its fallback `hearsay_prose_style_guide` tool for `/rewrite` Register 2 drafts and read-only named-record `pkb_*` tools. `ida` reads no URL itself. On Claude Code (CLI and Desktop Code tab), register the server under the exact name `pkb` in user or project MCP configuration (`~/.claude.json` or `.mcp.json`) so it takes precedence over any `claude.ai` connector and matches `agents/ida.md`'s `mcp__pkb__*` tool allowlist (Claude Desktop mounts `claude.ai` connectors under account-specific UUIDs that `mcp__pkb__*` cannot match).
- **`crew` plugin**: supplies `pauli`, `bayard`, and `james` (plus `worker` on Claude Code, kept in `ida.md`'s `Agent` allowlist so `james` can invoke it in coordinated Claude Code sessions; `worker.claude.md` is stripped on `agy` and OpenClaw).
