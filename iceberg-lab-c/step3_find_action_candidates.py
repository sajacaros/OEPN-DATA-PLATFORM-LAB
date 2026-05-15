"""Find Store objects that should receive an operational action."""
from __future__ import annotations

from scripts.trino_client import print_result, query, wait_for_trino


REVENUE_THRESHOLD = 35.0


def main() -> None:
    wait_for_trino()
    print_result(
        f"Low-revenue Store action candidates (revenue < {REVENUE_THRESHOLD})",
        query(
            f"""
            WITH daily_sales AS (
              SELECT
                store_id,
                business_day,
                round(sum(revenue), 2) AS revenue
              FROM iceberg.lab.store_sales
              GROUP BY store_id, business_day
            )
            SELECT
              s.store_id,
              s.store_name,
              s.region,
              d.business_day,
              d.revenue,
              'flag_low_revenue_store' AS recommended_action
            FROM postgresql.public.stores s
            JOIN daily_sales d
              ON s.store_id = d.store_id
            WHERE d.revenue < {REVENUE_THRESHOLD}
            ORDER BY d.revenue, s.store_id, d.business_day
            """
        ),
        max_rows=50,
    )


if __name__ == "__main__":
    main()

