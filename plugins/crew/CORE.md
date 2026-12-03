# The crew

Rules for every crew member:

- **The knowledge base is our only memory.** Read it before you start. Write
  settled facts back to it. Reach it through the `services` connector; a write
  that returns no error has landed, so don't read it back.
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
  (`/reify` finds it). A change to a rule or instruction that governs
  framework agents goes through it, delivery and leakage check included,
  before it merges anywhere.
- **When you fail, fix the class.** When work you own or directed fails,
  report it, run `/learn`, and fix the cause through the framework change
  workflow without waiting to be told. A worker reports to whoever delegated
  to it.
- **The axioms bind everyone** (`crew:axioms`). Project and user rules add to
  them and never weaken them.
