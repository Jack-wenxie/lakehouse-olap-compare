from __future__ import annotations

import argparse
import statistics
import time
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import duckdb

from .common import ensure_dir, sha256_json, write_json
from .workload import generate_workload


QUERY_NAME = "monthly_status_revenue"


def _sql_path(path: Path) -> str:
    return path.resolve().as_posix().replace("'", "''")


def _normalise(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, date):
        return value.isoformat()
    return value


def _run_query(root: Path) -> tuple[list[dict[str, Any]], list[dict[str, str]], str]:
    orders = root / "data" / "generated" / "orders.parquet"
    lineitem = root / "data" / "generated" / "lineitem.parquet"
    query = f"""
    SELECT
      o.status,
      CAST(date_trunc('month', o.order_date) AS DATE) AS order_month,
      COUNT(*)::INTEGER AS line_count,
      ROUND(SUM(l.extended_price * (1.0 - l.discount)), 4)::DOUBLE AS net_revenue,
      ROUND(AVG(l.quantity), 4)::DOUBLE AS avg_quantity
    FROM read_parquet('{_sql_path(orders)}') AS o
    JOIN read_parquet('{_sql_path(lineitem)}') AS l USING (order_id)
    WHERE l.ship_date < DATE '2024-05-01'
    GROUP BY o.status, order_month
    ORDER BY o.status, order_month
    """
    con = duckdb.connect(database=":memory:")
    cursor = con.execute(query)
    rows = [
        {desc[0]: _normalise(value) for desc, value in zip(cursor.description, row)}
        for row in cursor.fetchall()
    ]
    schema = [{"name": desc[0], "type": str(desc[1])} for desc in cursor.description]
    con.close()
    return rows, schema, query


def _sanitise_query(query: str, root: Path) -> str:
    replacements = {
        _sql_path(root / "data" / "generated" / "orders.parquet"): "data/generated/orders.parquet",
        _sql_path(root / "data" / "generated" / "lineitem.parquet"): "data/generated/lineitem.parquet",
    }
    sanitised = query
    for absolute_path, relative_path in replacements.items():
        sanitised = sanitised.replace(absolute_path, relative_path)
    return sanitised


def run_benchmark(root: Path) -> dict[str, Any]:
    workload = generate_workload(root)

    # Warm-up validates the query before timing. The small sample keeps this deterministic.
    rows, schema, query = _run_query(root)
    timings_ms: list[float] = []
    for _ in range(5):
        start = time.perf_counter()
        timed_rows, _, _ = _run_query(root)
        timings_ms.append((time.perf_counter() - start) * 1000)
        if timed_rows != rows:
            raise AssertionError("Timed query result drifted from warm-up result")

    result_hash = sha256_json(rows)
    baseline = {
        "benchmark_scope": "portable_workload_sanity",
        "day1_engine_scope": ["clickhouse", "starrocks"],
        "harness_engine": "duckdb",
        "query_name": QUERY_NAME,
        "query_result_hash": result_hash,
        "query_result_rows": len(rows),
        "result_schema": schema,
        "workload": workload,
        "claim_boundary": (
            "DuckDB is used only as the deterministic local SQL harness; this is not a "
            "ClickHouse-vs-StarRocks service benchmark."
        ),
    }
    raw_run = {
        "benchmark_scope": baseline["benchmark_scope"],
        "harness_engine": baseline["harness_engine"],
        "claim_boundary": baseline["claim_boundary"],
        "iteration_count": len(timings_ms),
        "latency_ms_best": round(min(timings_ms), 3),
        "latency_ms_median": round(statistics.median(timings_ms), 3),
        "latency_ms_all": [round(value, 3) for value in timings_ms],
        "query": _sanitise_query(query, root).strip(),
        "query_result_hash": result_hash,
        "query_result_preview": rows,
    }
    query_result = {
        "benchmark_scope": baseline["benchmark_scope"],
        "harness_engine": baseline["harness_engine"],
        "claim_boundary": baseline["claim_boundary"],
        "query_name": QUERY_NAME,
        "query": raw_run["query"],
        "query_result_hash": result_hash,
        "query_result_rows": len(rows),
        "result_schema": schema,
        "query_result": rows,
    }

    write_json(root / "benchmarks" / "baseline.json", baseline)
    write_json(root / "benchmarks" / "query-result.json", query_result)
    write_json(root / "benchmarks" / "raw" / "latest-query-benchmark.json", raw_run)
    return baseline


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    baseline = run_benchmark(args.root.resolve())
    print(
        "benchmark ok: "
        f"rows={baseline['query_result_rows']} "
        f"hash={baseline['query_result_hash']}"
    )


if __name__ == "__main__":
    main()
