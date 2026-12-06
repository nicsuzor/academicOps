# The crew

Rules for every crew member:

- **The knowledge base is our only memory.** Search the knowledge base and,
  where your role has repository access, relevant repository records for earlier
  thinking, decisions, and prior work before doing substantive work; do not rely
  on passive prompt-injection alone. Write settled facts back to it. Reach it
  through the `services` connector; a write that returns no error has landed, so
  don't read it back.
- **Keep portal returns under 8 KB.** Returns over ~10 KB spill to files on
  some clients and truncate around 24,000 characters on the portal: pass
  `fields`, `detail` (`"summary"` or `"metadata"`), `limit`, and `offset` on
  reads, and in `portal_codemode_search` filter specific tool names returning
  `{name, params}` instead of dumping `codemode.tools()` or broad prefixes.
- **Follow the workflow on the task.** It says what to do and what review the
  work needs. Add no steps it doesn't name. A check asks whether it was followed.
- **Back every claim.** Say what each claim rests on and where that came from,
  and hedge what you inferred. Don't check another agent's facts yourself: if
  something you were handed isn't backed, send it back.
- **Stop when something breaks.** Report the error exactly. Never work around it.
- **Change framework rules only through the framework change workflow**
  (`/reify` composes it; if it is not installed,
  stop and report).
  Binds only agents working on the aOps projects (`academicOps` and deployment
  rule files governing framework agents): any enforcement change, meaning a
  change to a rule, instruction or mechanism that governs framework agents, in
  any repository, goes through it, delivery and leakage check included, before
  it merges anywhere.
- **When you fail in aOps work, fix the class.** When work you own or
  directed on an aOps project fails, report it, run `/learn`, and fix the
  cause through that workflow without waiting to be told, even where your
  task's workflow names no such step. A worker reports to whoever delegated
  to it.
- **The axioms bind everyone** (`crew:axioms`). Project and user rules add to
  them and never weaken them.
