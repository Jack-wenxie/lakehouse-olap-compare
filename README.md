# lakehouse-olap-compare

Day-1 evidence pack for comparing a lakehouse plus OLAP stack under a local, no-runtime-download constraint.

Scope locked for day 1:
- Engine ledger: ClickHouse and StarRocks pinned Docker images.
- Supporting image ledger: Spark and Kafka pinned Docker images.
- Workload: deterministic synthetic TPC-H-like orders and lineitem parquet files.
- Benchmark: one local portable SQL sanity benchmark using DuckDB as the deterministic harness.
- Integrity: deterministic query results, source files, and the golden fixture are hashed in the stable artifact manifest; volatile timing raw output is kept separately.

The benchmark is not a ClickHouse-vs-StarRocks performance claim. It proves the workload, schema, result hash, and verification path before heavier engine-specific service runs are added in later checkpoints.

Run:

```powershell
scripts\verify.ps1
```

If Docker is unavailable, verify the frozen public image ledger and deterministic query chain with:

```powershell
scripts\verify.ps1 -SkipDocker
```
