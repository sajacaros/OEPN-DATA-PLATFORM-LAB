"""Write ontology action decisions back to PostgreSQL."""
from __future__ import annotations

from datetime import datetime

from scripts.trino_client import ensure_action_table, print_result, query, scalar, wait_for_trino


REVENUE_THRESHOLD = 35.0


def sql_string(value: object) -> str:
    return str(value).replace("'", "''")


def main() -> None:
    wait_for_trino()
    ensure_action_table()

    candidates = query(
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
          d.business_day,
          d.revenue
        FROM postgresql.public.stores s
        JOIN daily_sales d
          ON s.store_id = d.store_id
        WHERE d.revenue < {REVENUE_THRESHOLD}
        ORDER BY d.revenue, s.store_id, d.business_day
        """
    )

    created_at = datetime.now().replace(microsecond=0).isoformat(sep=" ")
    inserted = 0
    skipped = 0

    for store_id, store_name, business_day, revenue in candidates.rows:
        action_id = f"low-revenue-{store_id}-{business_day}"
        exists = scalar(
            f"""
            SELECT count(*)
            FROM postgresql.public.store_action_log
            WHERE action_id = '{sql_string(action_id)}'
            """
        )
        if exists:
            skipped += 1
            continue

        reason = f"{store_name} revenue was {revenue} on {business_day}, below threshold {REVENUE_THRESHOLD}"
        query(
            f"""
            INSERT INTO postgresql.public.store_action_log
            VALUES (
              '{sql_string(action_id)}',
              TIMESTAMP '{created_at}',
              {store_id},
              'flag_low_revenue_store',
              '{sql_string(reason)}',
              'open'
            )
            """
        )
        inserted += 1

    print(f"inserted actions: {inserted}")
    print(f"skipped existing actions: {skipped}")
    print_result(
        "StoreAction objects",
        query(
            """
            SELECT action_id, created_at, store_id, action_type, status, reason
            FROM postgresql.public.store_action_log
            ORDER BY created_at, action_id
            """
        ),
        max_rows=50,
    )


if __name__ == "__main__":
    main()

