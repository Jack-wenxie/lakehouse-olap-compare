# ADR 0001: Day-1 engine scope and benchmark boundary

## Status

Accepted for day-1 checkpoint.

## Context

The project must create local evidence for lakehouse and OLAP technology selection without runtime downloads. The prepared assets include pinned Docker images for ClickHouse, StarRocks, Spark, and Kafka. Doris is not part of the current pinned image ledger and is excluded from day-1 execution rather than downloaded during the run.

## Decision

Day 1 records ClickHouse and StarRocks as the OLAP engine scope through Docker image metadata and version ledger. The local query benchmark uses DuckDB only as a deterministic SQL harness over the generated workload.

## Consequences

- The checkpoint can verify workload generation, schema, result hash, manifest, and reproducibility quickly.
- The benchmark must not be described as ClickHouse-vs-StarRocks performance evidence.
- Later checkpoints may add service startup and engine-specific query execution after readiness is prepared in advance.

## Rollback Condition

If a future checkpoint requires direct ClickHouse or StarRocks service benchmarking, add a preparation-stage readiness gate first: container startup recipe, port conflict check, resource budget, and engine-specific golden outputs.

