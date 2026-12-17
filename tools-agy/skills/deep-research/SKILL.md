---
name: deep-research
description: Author deep-research prompts (Gemini, ChatGPT Pro, Perplexity) and capture outputs with figure extraction, local vision transcription, frontmatter, and wikilinks.
---

# Deep Research

Structure prompts for deep research and ingest outputs.

## Routing

- **Authoring prompts**: Formulate an investigation probe via `procedures/prompt-authoring.md`.
- **Capturing outputs**: Ingest a Google Doc URL or ID from an external run via `procedures/pkb-capture.md`.

## Lifecycle Overview

1. **Frame probe**: Craft the prompt.
2. **Capture**: Download document, transcribe rasterized equations/diagrams, and store at the target destination.
3. **Update tracking**: Link `research_output` on any sourcing task to the captured note.

## Prerequisites & Guardrails

- Require `rclone` configured with a `gdrive` remote (`rclone lsd gdrive:`).
- Gemini Deep Research accepts at most 10 file attachments per run; keep any source bundle for a Gemini run to 10 files or fewer.
- Preserve raw outputs and Works Cited blocks verbatim without summarisation.
- Transcribe diagrams and rasterized math via local vision; never send images to external OCR services.
- Present unclear transcription items for confirmation in interactive runs; flag them when headless.

## Verification

1. Output note exists at the target location (default `knowledge/<topic>/<slug>.md` for PKB capture), with valid frontmatter and wikilinks.
2. Every embedded figure has descriptive alt-text and exists in the figure directory (default `figures/<note-id>/` under the topic directory).
3. Any sourcing task records the output link (`research_output` -> note ID) and completion status.
