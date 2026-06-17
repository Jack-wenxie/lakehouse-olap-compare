from __future__ import annotations

from pathlib import Path

import duckdb

from .common import ensure_dir, sha256_file


ORDERS_ROWS = 1_000
LINEITEM_ROWS = 6_000


def _sql_path(path: Path) -> str:
    return path.resolve().as_posix().replace("'", "''")


def generate_workload(root: Path) -> dict[str, object]:
    data_dir = ensure_dir(root / "data" / "generated")
    orders_path = data_dir / "orders.parquet"
    lineitem_path = data_dir / "lineitem.parquet"

    con = duckdb.connect(database=":memory:")
    con.execute(
        f"""
        COPY (
          SELECT
            i::INTEGER AS order_id,
            ((i * 17) % 250)::INTEGER AS customer_id,
            (DATE '2024-01-01' + CAST(i % 90 AS INTEGER)) AS order_date,
            CASE i % 3
              WHEN 0 THEN 'OPEN'
              WHEN 1 THEN 'FULFILLED'
              ELSE 'PENDING'
            END AS status,
            CASE i % 4
              WHEN 0 THEN 'LOW'
              WHEN 1 THEN 'MEDIUM'
              WHEN 2 THEN 'HIGH'
              ELSE 'URGENT'
            END AS priority
          FROM range(1, {ORDERS_ROWS + 1}) AS t(i)
        ) TO '{_sql_path(orders_path)}' (FORMAT PARQUET)
        """
    )
    con.execute(
        f"""
        COPY (
          SELECT
            i::INTEGER AS lineitem_id,
            (((i - 1) % {ORDERS_ROWS}) + 1)::INTEGER AS order_id,
            ((i * 13) % 500)::INTEGER AS part_id,
            (1 + (i % 9))::INTEGER AS quantity,
            CAST(100.0 + ((i * 7) % 200) * 3.25 AS DOUBLE) AS extended_price,
            CAST((i % 6) * 0.01 AS DOUBLE) AS discount,
            (DATE '2024-01-02' + CAST(i % 120 AS INTEGER)) AS ship_date
          FROM range(1, {LINEITEM_ROWS + 1}) AS t(i)
        ) TO '{_sql_path(lineitem_path)}' (FORMAT PARQUET)
        """
    )
    con.close()

    return {
        "dataset": "synthetic_tpch_like_day1",
        "orders_rows": ORDERS_ROWS,
        "lineitem_rows": LINEITEM_ROWS,
        "files": {
            "orders": {
                "path": "data/generated/orders.parquet",
                "sha256": sha256_file(orders_path),
            },
            "lineitem": {
                "path": "data/generated/lineitem.parquet",
                "sha256": sha256_file(lineitem_path),
            },
        },
    }

