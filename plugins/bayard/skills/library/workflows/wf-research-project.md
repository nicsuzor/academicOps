---
id: wf-research-project
title: Research project
type: template
description: "Planning: sequence an empirical or computational research project -- MVP exploration, build and live proof (including a tiny live run), the researcher's sign-off, then data collection and analysis, with a workbook at the start of the book alongside the paper."
tags:
  - wf-template
  - composite
  - research
---

## What this does

Sequences an empirical or computational project so nothing collects or generates research data before a complete pipeline is proven live and the researcher has signed off on the research design.

## Conventions

- Agents help an academic do their own analysis and make their own decisions.
- The book holds a **workbook** and a **paper**, usually together. The workbook sits at the start of the book, for the academic's eyes only, alongside the paper writing: the methodology stepped through stage by stage, each stage next to its collection logs, proofs, and completeness and quality checks, plus the exploratory analyses that let the researcher choose a direction. It exists while the paper is written and need not go into the paper.
- Phases are functional; name each plainly (never coded labels like `Stage 2`; replace inherited ones, keeping the old label once as an alias).
- Name where each data class's authoritative copy lives (usually versioned source files with backup); a warehouse is an access layer, not the record. Run outputs are crystallised into durable storage, which becomes the official copy.
- Source records are immutable; transforms are separate from presentation.

## Phases

1. **Exploration**: question, source realities, domain standards, task preferences; the simplest MVP route; concise MADRs. Decide only what a running MVP on existing data needs; defer codings, labels, rubrics, thresholds, model rosters and run counts.
2. **Build and live proof**: the whole data-phase pipeline (storage, run config, collection path, ingestion, transforms, analysis, report), run live on existing data plus a tiny live sample (a handful of calls on the cheapest live models) shown flowing through every part; a live-proven data-to-analysis contract. The tiny live run proves the pipeline runs end to end and is reported as ran or did not run, with what failed if anything; it supports no conclusion, so the report makes no claims about rates, group differences or bias from it. Each pipeline stage gets its workbook chapter as it is proven. The researcher's direction to build is enough to start.
3. **Sign-off**: only once every part of the contract is live-proven, the package (spec, build, workbook so far, resource log, run receipts, MADRs, contract) goes to the researcher, so what they sign is research design alone.
4. **Data and analysis**: after their recorded sign-off, collect and analyse against the contract; small batch first, scale in steps; extend the workbook stage by stage with its checks and exploratory analyses; a MADR per material decision.

## Graph rules

One sign-off gate per boundary, depending on every build and proof task. Downstream collection and analysis tasks sit at `inbox`, depending on the gate, until the researcher releases them.
