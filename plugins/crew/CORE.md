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
