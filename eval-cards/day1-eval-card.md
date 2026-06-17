# Evaluation Card: day-1 local query sanity benchmark

## Objective

Prove that the project can generate a small workload, run one deterministic local analytical query, capture result schema and hashes, and verify the evidence without runtime downloads.

## Engine Boundary

- ClickHouse and StarRocks are captured in the Docker image ledger.
- DuckDB is used as the local deterministic SQL harness for the portable query.
- The result is not a ClickHouse-vs-StarRocks performance comparison.

## Metrics

- Workload row counts.
- Query result row count.
- Query result hash.
- Best and median latency for the local harness query.
- Docker image presence and pinned tags.

## Pass Criteria

`scripts/verify.ps1` must pass with:

- Python imports for `duckdb`, `pyarrow`, and `pyiceberg`.
- Docker image manifest present for ClickHouse, StarRocks, Spark, and Kafka.
- Golden fixture assertions against row counts, result schema, and query result hash.
- Stable artifact manifest containing deterministic evidence files, source files, and the golden fixture. Volatile timing raw output stays outside the stable manifest.
