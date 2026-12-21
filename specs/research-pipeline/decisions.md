---
title: Research pipeline template decisions
status: ready
---

# Research pipeline template decisions

Design decisions governing the reusable research-project scaffolding template stored inside this repository. Cloud storage and warehouse layering live in [data-plane.md](data-plane.md).

## Scope

- Serves active development plus reliable long-term access and proof for the project developer.
- Long-term archiving for external replication is a separate concern because research datasets are often partially private.
- Replication-specific scaffolding is excluded from the base template, while Parquet export is retained.

## Template structure and integrity layer

- **Living location**: both the thin Copier template and its accompanying agent instructions live inside this repository rather than a separate public template repository.
- **No shared dbt package**: agent instructions replace any centrally maintained shared dbt package.
- **Data-source-agnostic dbt tests**: new projects ship current dbt best practices with tests over inputs and derived outputs that do not depend on a specific source system.
- **Deterministic checks only**: the integrity layer specifies required property tests and CI checks per output type. Every automated check is deterministic code; qualitative judgment and gold-standard subsamples stay with humans rather than models.
- **No assumed orchestration library**: do not assume a specific LLM pipeline framework; not every project uses one.

## Engine, storage, and container policy

- **One SQL engine per project**: choose either DuckDB or BigQuery per project; do not write dual-dialect SQL targeting both engines (provisional).
- **GCS snapshots over Git LFS**: long-term archives use versioned GCS snapshots with a git content-hash manifest; Git LFS is dropped.
- **No persisted local DB cache**: reconsider only if reads prove slow in use.
- **Ephemeral containers**: commit and push every change to an upstream branch promptly rather than relying on container disk state.
- **Data classes**: organize data into **observations**, **corpus** (versioned because formatting and included components change; labels currently coexist with corpus files), and **experiments**, keeping private data fenced off in one bucket across two pipelines (`BigQuery -> dbt -> BigQuery` and `BigQuery -> GCS backup`).
