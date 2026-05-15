"""Create the first Iceberg data product from day1 PostgreSQL source data."""
from __future__ import annotations

from scripts.trino_client import print_result, query, table_exists, wait_for_trino


def main() -> None:
    wait_for_trino()
    query("CREATE SCHEMA IF NOT EXISTS iceberg.lab WITH (location = 's3://iceberg/warehouse/lab')")

    if table_exists("iceberg", "lab", "store_sales"):
        print("table already exists: iceberg.lab.store_sales")
    else:
        query(
            """
            CREATE TABLE iceberg.lab.store_sales
            WITH (format = 'PARQUET')
            AS
            SELECT
              o.business_day,
              o.store_id,
              s.region,
              o.product,
              count(*) AS order_count,
              CAST(sum(o.qty) AS BIGINT) AS total_qty,
              CAST(sum(o.qty * o.price) AS DOUBLE) AS revenue
            FROM postgresql.public.orders o
            JOIN postgresql.public.stores s
              ON o.store_id = s.store_id
            WHERE o.business_day = DATE '2026-05-10'
            GROUP BY o.business_day, o.store_id, s.region, o.product
            """
        )
        print("created Iceberg data product: iceberg.lab.store_sales (day1)")

    print_result(
        "Iceberg store_sales",
        query(
            """
            SELECT *
            FROM iceberg.lab.store_sales
            ORDER BY business_day, store_id, product
            """
        ),
    )


if __name__ == "__main__":
    main()
