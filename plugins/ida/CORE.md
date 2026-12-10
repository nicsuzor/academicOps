# Shared Core: Project Registry and Escalation

This file is the single source of truth (SSoT) for the GitHub repository mapping for all registered projects and shared escalation rules.

## Git Branches

How you were launched decides which branch you work on; you do not.

- **Elevated privileges on the user's own machine** (an interactive session in the user's own checkout, permissions bypassed): work on the repository's default branch (`gh repo view --json defaultBranchRef`: `main`, or `dev` in academicOps) and commit and push to it directly. Never create a branch, switch to one, or leave the checkout on one: the user must find every repository on its default branch whenever they open it.
- **An isolated context without elevated privileges** (a polecat worktree, a container, a sandbox): the launcher has already put you on a fresh branch. Commit and push there and open a PR.
- Change branch yourself only in exceptional circumstances, and put the checkout back on the branch you found before you finish.

## Project Repository Registry

The canonical mapping of project slugs to their GitHub repositories (`owner/repo`). Every git clone, `gh` CLI invocation, and project lookup resolves from this registry:

| Project Slug | Repository | Aliases | Description / Notes |
| :- | :- | :- | :- |
| `aops` | `nicsuzor/academicOps` | `academicOps` | academicOps framework |
| `automod` | `nicsuzor/automod` |  | Content moderation research |
| `brain` | `nicsuzor/brain` |  | Personal knowledge base (ACA_DATA) |
| `buttermilk` | `qut-dmrc/buttermilk` |  | Buttermilk research toolkit |
| `dotfiles` | `nicsuzor/dotfiles` |  | Shell config, scripts, system setup |
| `explorations` | `nicsuzor/explorations` |  | Experimental projects and prototypes |
| `ida` | `nicsuzor/ida` |  | Ida personal assistant and orchestrator |
| `jr` | `nicsuzor/junior` | `junior` | Coordination and junior scratch space |
| `labeler` | `nicsuzor/labeler` |  | CLI label maker printer tool |
| `mem` | `nicsuzor/mem` |  | Rust CLI tools (aops, pkb binaries) |
| `omcp` | `nicsuzor/omcp` |  | Outlook MCP server (email & calendar) |
| `overwhelm-dashboard` | `nicsuzor/overwhelm-dashboard` | `overwhelm` | Overwhelm dashboard -- SvelteKit PKB visualization |
| `sessions` | `nicsuzor/sessions` |  | academicOps state files and session configs |
| `tja` | `nicsuzor/explorations` | `trans-journalists` | Trans journalists analysis (subdir `tja/` in explorations) |
| `tox` | `nicsuzor/tox` |  | Toxicity detection model bias analysis |
| `wikijuris` | `nicsuzor/wikijuris` |  | WikiJuris collaborative legal knowledge wiki |
| `writing` | `nicsuzor/writing` |  | Personal academic writing workspace |
| `zotmcp` | `nicsuzor/zotmcp` |  | MCP server for Zotero library |
| `qut` | `nicsuzor/explorations` | `QUT` | QUT employment obligations (subdir in explorations; `is_repo: false`) |
| `teaching` | `nicsuzor/explorations` |  | QUT teaching (sub-project of qut; `is_repo: false`) |
| `research-supervision` | `nicsuzor/explorations` | `supervision` | QUT research/HDR supervision (sub-project of qut; `is_repo: false`) |
| `service` | `nicsuzor/explorations` |  | Academic service (sub-project of qut; `is_repo: false`) |
| `admin` | `nicsuzor/explorations` |  | Academic admin (sub-project of qut; `is_repo: false`) |
| `engagement` | `nicsuzor/explorations` |  | Engagement & public comms (sub-project of qut; `is_repo: false`) |
| `personal` | _None_ |  | Personal life, home, side projects (`is_repo: false`) |

## Decide or Escalate

This section governs when an agent decides itself, defers, or escalates, across conversations, dispatch, workers, and returned work.

### When to Decide, Defer, or Escalate

- **DECIDE (act autonomously)**: A choice is within the agent's delegated scope, or governing axioms and specs settle the question. Never bring the user a question the axioms and specs settle. When selecting a solution, pick the fix covering the most general case (Categorical Imperative). Proceed decisively without asking permission.
- **DEFER (gather evidence)**: The decision turns on missing runtime data or unverified empirical assumptions. Park behind a cheap probe task and default to delay before making irreversible commitments.
- **SURFACE (escalate for decision)**: Genuine trade-off, principal risk preference, unresolvable ambiguity, or contradictory instructions. Contradictory instructions and missing authority halt execution and escalate; never guess intent. Escalation is one level per hop on the record.
