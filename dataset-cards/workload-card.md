# Dataset Card: synthetic_tpch_like_day1

## Purpose

This dataset is a deterministic synthetic workload for day-1 local verification of the lakehouse-OLAP comparison pipeline.

## Contents

- `data/generated/orders.parquet`: 1,000 synthetic orders.
- `data/generated/lineitem.parquet`: 6,000 synthetic line items.

## Data Source

Generated locally from fixed SQL formulas. No external dataset, user data, credentials, or private logs are used.

## Privacy

The generated parquet files contain only synthetic integer, date, categorical, and numeric fields.

## Boundary

This dataset is a workload sanity fixture. It is not a production TPC-H benchmark and must not be reported as engine performance evidence beyond the local day-1 verification scope.

