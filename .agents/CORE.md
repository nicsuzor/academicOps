# Working on academicOps

This repository holds the `academicOps` (`aops`) framework.

## Orientation

- What the framework is for and the principles every change is judged against: [`specs/VISION.md`](../specs/VISION.md) (read before designing or reviewing any change)
- Architecture, plugin layout, hooks, and build stages: [`specs/ARCHITECTURE.md`](../specs/ARCHITECTURE.md) (read before scoping changes; never restate it)
- Design specifications: [`specs/README.md`](../specs/README.md)
- Project-local rules: [`.agents/rules/`](rules/) (applied on top of [`plugins/crew/skills/axioms/`](../plugins/crew/skills/axioms/))

## Repository Constraints

- **Integration base branch**: Active development and pull requests target `dev`; retarget PRs pointing elsewhere.
- **Pre-approval PR readiness and consolidation**: Related changes gather on a shared feature branch (`bundle/<slug>` or `feat/<slug>`) targeting `dev` (merging reviewed constituent branches and closing absorbed PRs), needing green CI and a description-only compliance check before user approval; standalone PRs pass full three-lens review pre-approval, and rebase, conflict resolution, and combined review happen after approval before merge.
- **Shared plugin code**: Code used by more than one plugin lives in `lib/` and is injected at build time; duplicate copies fail the build.
- **Plugin isolation**: A plugin never reads another plugin's files (only `lib/`).
- **No hardcoded defaults**: Endpoints, URLs, hosts, paths, tokens, and credentials come from the environment or client `userConfig`, never hardcoded in shipped artifacts.
- **Installed runtime plugins are read-only**: Never modify `~/.gemini/config/plugins/` or `~/.claude/plugins/`; edit only the source repository.
- **Scratch files & disposable polecats**: Write temporary in-session validation files inside repo-local `scratch/` (gitignored), never `/tmp` or external scratchpads. Any interactive-container `scratch` folder belongs strictly to interactive containers and is inaccessible to polecats; polecats run in totally disposable containers where nothing is persisted except what they save to GitHub or the PKB.
- **Workspaces and worktrees**: Create git worktrees and clones under `$POLECAT_HOME/worktrees`, never inside the repository or `.agents/`.

## Build and Test

```bash
make build          # assemble dist/ for every plugin, both clients
make install-dev    # build and install dist/ as local development marketplace
make uninstall-dev  # restore the released marketplace
make test           # run pytest suite
make lint           # ruff check, documented-reference check, basedpyright
make format         # ruff format and dprint fmt
```

Run `make format` before committing.
