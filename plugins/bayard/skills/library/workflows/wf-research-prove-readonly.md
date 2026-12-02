---
id: wf-research-prove-readonly
title: Research prove read-only
type: template
description: "Worker: build a research pipeline's whole data-phase path and prove it live on existing data plus a tiny live sample, adding each proven stage's workbook chapter and ending in a live-proven data-to-analysis contract."
tags:
  - wf-template
  - research
---

## What this step does

Builds and proves a research pipeline under tentative approval. A proof without a live run through the collection path proves nothing.

## Obligations

- **Ground**: read the tentative design, its MADRs, the live sources and configs. Put no research-design choice to the researcher in this pass.
- **Source of truth**: record where authoritative inputs live; a warehouse is an access layer.
- **Build everything the data phase needs**: storage and layout, run config, collection path, ingestion, transforms, analysis tooling, report. No placeholder filters or schemas, simulated writes, dummy sinks or mocks.
- **Boundaries**: never modify existing systems, live configs, source datasets or labels. Create new resources only with each one logged.
- **Live on existing data**: run the real pipeline end to end, through to the rendered report.
- **Tiny live sample**: a handful of calls on the cheapest live models through the collection path, outputs shown arriving at every stage. These are test settings and throwaway outputs, never research data. Nothing beyond that sample collects or generates data or changes labels or codings. The tiny live run proves the pipeline runs end to end and is reported as ran or did not run, with what failed if anything; it supports no conclusion, so the report makes no claims about rates, group differences or bias from it.
- **Workbook chapters**: as each pipeline stage is proven, add its chapter to the workbook at the start of the book: the method as run, next to its run logs, receipts and proofs, and its completeness and data-quality checks rendered from the actual test runs.
- **Safeguards**: before any costly or hard-to-reverse run, estimate volume and cost, run a small batch first, scale in steps. If a live step needs credentials this worker lacks, halt and say so; never mock it.
- **Forks**: record each new decision fork as a concise MADR.
- **Contract**: specify the data-to-analysis contract (schemas, formats, provenance keys, invariants, expected cost and failure modes); every part must have been exercised live. Anything unbuilt or unexercised means keep building, not file it.

## Output

Committed to the working branch or the task's named location: the build, the workbook chapters, the resource log, live run receipts, MADRs and the contract.
