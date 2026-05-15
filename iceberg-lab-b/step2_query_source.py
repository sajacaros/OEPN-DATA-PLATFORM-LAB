"""Query PostgreSQL source data through Trino."""
from __future__ import annotations

from scripts.trino_client import print_result, query, wait_for_trino


def main() -> None:
    wait_for_trino()
    print_result("Catalogs", query("SHOW CATALOGS"))
    print_result("Source tables", query("SHOW TABLES FROM postgresql.public"))
    print_result(
        "Operational source orders joined with stores",
        query(
            """
            SELECT
              o.business_day,
              o.order_id,
              s.region,
              s.store_name,
              o.product,
              o.qty,
              o.price
            FROM postgresql.public.orders o
            JOIN postgresql.public.stores s
              ON o.store_id = s.store_id
            ORDER BY o.order_id
            """
        ),
    )


if __name__ == "__main__":
    main()
