# Working on academicOps

This repository holds the `academicOps` (`aops`) framework.

## Orientation

- Design principles: [`specs/VISION.md`](../specs/VISION.md) (read before designing or reviewing any change)
- Plugin layout, hooks, and build stages: [`specs/ARCHITECTURE.md`](../specs/ARCHITECTURE.md) (read before scoping changes; never restate it)
- Specifications & decisions: [`specs/README.md`](../specs/README.md) and [`specs/decisions/INDEX.md`](../specs/decisions/INDEX.md)
- Project-local rules: [`.agents/rules/`](rules/) (applied on top of [`plugins/ida/skills/axioms/`](../plugins/ida/skills/axioms/))

## Framework Governance

- When working on this repository or deployment rule files governing framework agents, route rule, instruction, or mechanism changes through the framework change workflow ([`.agents/rules/enforcement-changes.md`](rules/enforcement-changes.md)).
- Diagnose owned framework faults via `/learn` and fix the cause through that workflow.

## Repository Constraints

- **Integration base branch**: Target `dev` for active development and pull requests; retarget PRs pointing elsewhere.
- **Shared plugin code & isolation**: Put code shared across plugins in `lib/` (injected at build time; duplicates fail the build); a plugin never reads another plugin's files.
- **No hardcoded defaults**: Read endpoints, URLs, hosts, paths, tokens, and credentials from the environment or client `userConfig`; never hardcode them in shipped artifacts.
- **Installed runtime plugins are read-only**: Edit only this source repository, never `~/.gemini/config/plugins/` or `~/.claude/plugins/`.
- **Workspaces and worktrees**: Create git worktrees and clones under `$POLECAT_HOME/worktrees`, never inside the repository or `.agents/`.

## Build and Test

```bash
make build          # assemble dist/ for every plugin, all clients
make install-dev    # build and install dist/ as local development marketplace
make uninstall-dev  # restore the released marketplace
make test           # run pytest suite
make lint           # ruff check, documented-reference check, basedpyright
make format         # ruff format and dprint fmt
```

Run `make format` before committing.
