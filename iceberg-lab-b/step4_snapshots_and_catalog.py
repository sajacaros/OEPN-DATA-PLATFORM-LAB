"""Inspect Iceberg snapshots and the PostgreSQL-backed JDBC catalog."""
from __future__ import annotations

from scripts.trino_client import print_result, query, table_exists, wait_for_trino


def main() -> None:
    wait_for_trino()
    print_result(
        "Iceberg snapshots",
        query(
            """
            SELECT committed_at, snapshot_id, operation, summary
            FROM iceberg.lab."store_sales$snapshots"
            ORDER BY committed_at
            """
        ),
    )
    print_result("PostgreSQL tables inside iceberg_catalog DB", query("SHOW TABLES FROM catalogdb.public"))

    if table_exists("catalogdb", "public", "iceberg_tables"):
        print_result(
            "JDBC catalog table pointers",
            query(
                """
                SELECT catalog_name, table_namespace, table_name, metadata_location
                FROM catalogdb.public.iceberg_tables
                ORDER BY table_namespace, table_name
                """
            ),
        )
    else:
        print("iceberg_tables table not found yet; run step3_create_data_product.py first")


if __name__ == "__main__":
    main()
