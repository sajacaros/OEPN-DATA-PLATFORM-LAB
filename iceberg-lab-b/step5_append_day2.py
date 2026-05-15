"""Append day2 source data into the Iceberg data product."""
from __future__ import annotations

from scripts.trino_client import print_result, query, scalar, wait_for_trino


DAY2 = "2026-05-11"


def main() -> None:
    wait_for_trino()
    existing = scalar(f"SELECT count(*) FROM iceberg.lab.store_sales WHERE business_day = DATE '{DAY2}'")
    if existing:
        print(f"skipped day2 append: business_day {DAY2} already present")
    else:
        query(
            f"""
            INSERT INTO iceberg.lab.store_sales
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
            WHERE o.business_day = DATE '{DAY2}'
            GROUP BY o.business_day, o.store_id, s.region, o.product
            """
        )
        print(f"appended source day2 into Iceberg: {DAY2}")

    print_result(
        "Revenue by day and region",
        query(
            """
            SELECT business_day, region, count(*) AS product_groups, round(sum(revenue), 2) AS revenue
            FROM iceberg.lab.store_sales
            GROUP BY business_day, region
            ORDER BY business_day, region
            """
        ),
    )


if __name__ == "__main__":
    main()
