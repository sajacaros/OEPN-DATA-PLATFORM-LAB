"""Add a new column and append day3 campaign data."""
from __future__ import annotations

from scripts.trino_client import column_exists, print_result, query, scalar, wait_for_trino


DAY3 = "2026-05-12"


def main() -> None:
    wait_for_trino()

    if column_exists("iceberg", "lab", "store_sales", "campaign_id"):
        print("column already exists: campaign_id")
    else:
        query("ALTER TABLE iceberg.lab.store_sales ADD COLUMN campaign_id VARCHAR")
        print("added column: campaign_id")

    existing = scalar(f"SELECT count(*) FROM iceberg.lab.store_sales WHERE business_day = DATE '{DAY3}'")
    if existing:
        print(f"skipped day3 append: business_day {DAY3} already present")
    else:
        query(
            f"""
            INSERT INTO iceberg.lab.store_sales (
              business_day,
              store_id,
              region,
              product,
              order_count,
              total_qty,
              revenue,
              campaign_id
            )
            SELECT
              o.business_day,
              o.store_id,
              s.region,
              o.product,
              count(*) AS order_count,
              CAST(sum(o.qty) AS BIGINT) AS total_qty,
              CAST(sum(o.qty * o.price) AS DOUBLE) AS revenue,
              'spring-promo' AS campaign_id
            FROM postgresql.public.orders o
            JOIN postgresql.public.stores s
              ON o.store_id = s.store_id
            WHERE o.business_day = DATE '{DAY3}'
            GROUP BY o.business_day, o.store_id, s.region, o.product
            """
        )
        print(f"appended source day3 with campaign_id into Iceberg: {DAY3}")

    print_result(
        "Campaign column after schema evolution",
        query(
            """
            SELECT business_day, region, product, revenue, campaign_id
            FROM iceberg.lab.store_sales
            ORDER BY business_day, region, product
            """
        ),
        max_rows=50,
    )


if __name__ == "__main__":
    main()
