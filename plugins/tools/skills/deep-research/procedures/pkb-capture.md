---
name: pkb-capture
parent_skill: deep-research
---

# Capturing Deep Research into the Knowledge Base

Follow the configured knowledge-base server's instructions and capture/task-graph guides for note schemas, frontmatter, and task-linking conventions.

## Workflow

### 1. Pre-flight & Download

- When the composed workflow tracks a sourcing task, verify it exists (in the task tracker); verify `rclone lsd gdrive:` succeeds (required by `scripts/fetch.sh` as the sole Google Docs export route).
- Download artifacts to temporary workspace:
  ```bash
  scripts/fetch.sh <gdoc-url-or-id> <tmp-dir>/deep-research-<date>/<slug>
  ```
  Produces `doc.md`, `doc.docx`, and extracted raw images in `figures/`.

### 2. Transcribe Figures (Local Vision)

Google Docs rasterizes equations and math. Recover using local agent vision:

- Map markdown prose references (`![][imageN]`) to storage-order PNGs in `figures/` by visual inspection.
- Classify each figure: LaTeX (`$...$` or `$$...$$`), diagram (caption + structural description), markdown table, or decorative (skip).
- Build transcription JSON mapping ref IDs to LaTeX or alt-text. In interactive workflows, present the table to the user for batch confirmation; in headless workflows, proceed per task instructions.

### 3. Stage Figures & Rewrite Markdown

- Stage non-formula images in the workflow-specified figure directory (default `knowledge/<topic>/figures/<note-id>/` when knowledge-base capture is selected).
- Rewrite markdown references:
  ```bash
  python3 scripts/rewrite.py <source.md> <note-id> <map.json> <output.md>
  ```
- Verify zero untranscribed image tags remain (confirm via exact-string search that zero raw `![][image` tags and zero `**[UNMAPPED image` markers remain in `<output.md>`).

### 4. Create Knowledge Note & Update Task

- Store the transcribed note at the destination directed by the composed workflow and task (default `knowledge/<topic>/<slug>.md` when knowledge-base capture is selected), following the knowledge base's capture conventions, citing the source document URL and any sourcing task, with citations preserved.
- Update any sourcing task in the task tracker per the composed workflow (a link to the captured note, status, and completion evidence), then remove `<tmp-dir>` working files.

## Failure Handling

- **Download client (`rclone`) failure**: Halt and report verbatim (in interactive workflows, prompt the user to run `rclone config` so `scripts/fetch.sh` can access the `gdrive` remote).
- **Missing task**: When a sourcing task is required by the composed workflow and missing, halt and request the target task ID (from the user in interactive workflows or the supervisor in headless workflows) before proceeding.
- **Unclear formula**: Transcribe best-effort and flag for verification (to the user in interactive workflows, or in task/handback notes in headless workflows).
