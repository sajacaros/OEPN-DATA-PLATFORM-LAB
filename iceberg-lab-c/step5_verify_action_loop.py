"""Read back the action loop: Store -> DailyStoreSales -> StoreAction."""
from __future__ import annotations

from scripts.trino_client import ensure_action_table, print_result, query, wait_for_trino


def main() -> None:
    wait_for_trino()
    ensure_action_table()
    print_result(
        "Action loop: Store + latest revenue + actions",
        query(
            """
            WITH daily_sales AS (
              SELECT
                store_id,
                business_day,
                round(sum(revenue), 2) AS revenue,
                row_number() OVER (PARTITION BY store_id ORDER BY business_day DESC) AS rn
              FROM iceberg.lab.store_sales
              GROUP BY store_id, business_day
            )
            SELECT
              s.store_id,
              s.store_name,
              s.region,
              d.business_day AS latest_sales_day,
              d.revenue AS latest_revenue,
              a.action_type,
              a.status,
              a.reason
            FROM postgresql.public.stores s
            LEFT JOIN daily_sales d
              ON s.store_id = d.store_id
             AND d.rn = 1
            LEFT JOIN postgresql.public.store_action_log a
              ON s.store_id = a.store_id
            ORDER BY s.store_id, a.created_at
            """
        ),
        max_rows=50,
    )


if __name__ == "__main__":
    main()

