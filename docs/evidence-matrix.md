# Evidence Matrix

| Required evidence | File |
|---|---|
| Workload small sample | `data/generated/orders.parquet`, `data/generated/lineitem.parquet` |
| Engine/version ledger | `manifests/docker-images.json` |
| Docker image manifest | `manifests/docker-images.json` |
| One local query benchmark | `benchmarks/query-result.json`, `benchmarks/raw/latest-query-benchmark.json` |
| Result schema | `benchmarks/baseline.json` |
| Verify script | `scripts/verify.ps1` |
| ADR | `docs/adr/0001-day1-engine-scope.md` |
| RCA | `docs/rca.md` |
| Dataset card | `dataset-cards/workload-card.md` |
| Eval card | `eval-cards/day1-eval-card.md` |
| Stable artifact manifest | `manifests/artifact-manifest.json` |

## Evidence Boundary

The day-1 benchmark is a deterministic local query sanity check. It is not a ClickHouse-vs-StarRocks service benchmark.
`benchmarks/raw/latest-query-benchmark.json` keeps volatile timing evidence and is intentionally excluded from the stable artifact manifest.
