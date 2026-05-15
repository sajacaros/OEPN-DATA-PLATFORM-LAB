"""Resolve ontology-like Store objects by joining PostgreSQL and Iceberg catalogs."""
from __future__ import annotations

from scripts.trino_client import print_result, query, wait_for_trino


def main() -> None:
    wait_for_trino()
    print_result(
        "Store objects enriched with Iceberg sales",
        query(
            """
            WITH daily_sales AS (
              SELECT
                store_id,
                business_day,
                round(sum(revenue), 2) AS revenue,
                sum(total_qty) AS total_qty,
                max(campaign_id) AS campaign_id
              FROM iceberg.lab.store_sales
              GROUP BY store_id, business_day
            )
            SELECT
              s.store_id,
              s.store_name,
              s.region,
              d.business_day,
              d.total_qty,
              d.revenue,
              d.campaign_id
            FROM postgresql.public.stores s
            JOIN daily_sales d
              ON s.store_id = d.store_id
            ORDER BY s.store_id, d.business_day
            """
        ),
        max_rows=50,
    )


if __name__ == "__main__":
    main()

