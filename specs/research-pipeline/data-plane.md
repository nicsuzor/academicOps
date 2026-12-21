---
title: Research data plane architecture
status: ready
---

# Research data plane architecture

Data-plane design for reproducible humanities, arts, and social sciences (HASS) research pipelines on cloud object storage and analytical warehouses. Related pipeline template decisions live in [decisions.md](decisions.md).

## Three layers, one source of truth

- **Inputs (source of truth)**: local repository files versioned in git.
- **Warehouse (live access layer)**: BigQuery aggregates and joins sources for live analysis; it is not the source of truth because it lacks independent backup and versioning.
- **Backup and official outputs**: cloud object storage (GCS) backs up both inputs and warehouse tables. Prediction-run outputs start wherever first written and are crystallised into GCS as the official archived copy.
- **Reads (no persisted local cache)**: avoid persisted local database caches unless reads prove slow in real use. Use DuckDB in memory over Parquet snapshots for fast, credential-free, frozen-state renders without risking lost local edits.
- **Archive**: immutable, versioned snapshots rebuildable from inputs; never edit archive snapshots by hand.

## Boundaries of dbt

- `dbt seed` uploads small CSV files from the repository into BigQuery tables (reloading on each run; schema changes require `--full-refresh`). It is documented for CSV only and unsuitable for large files.
- Because BigQuery executes the SQL, dbt cannot join a local file with a BigQuery table without uploading the file first.
- Load YAML, JSONL, and Parquet via `bq load` or GCS external tables (`dbt-external-tables`).
- Bucket layout and GCS backups stay outside dbt.

## Snapshot archiving and credentials

- Use plain versioned GCS snapshots with bucket lifecycle rules and a git-tracked manifest of content hashes. Partition datasets across stable keys so small record edits only rewrite affected partitions; add DVC with a GCS remote only if git-native dataset tracking is needed.
- **Ephemeral worker credentials**: hosted cloud containers reach warehouses through platform-supplied credentials (no keys stored in repositories, container images, or checked-in configs). Unprivileged isolated worker containers hold no warehouse credentials.
