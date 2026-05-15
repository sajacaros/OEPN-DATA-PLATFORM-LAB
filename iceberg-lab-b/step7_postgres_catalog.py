"""Show what PostgreSQL stores for the Iceberg JDBC catalog."""
from __future__ import annotations

from scripts.trino_client import print_result, query, table_exists, wait_for_trino


def main() -> None:
    wait_for_trino()
    print_result("Tables in PostgreSQL ops_source", query("SHOW TABLES FROM postgresql.public"))
    print_result("Tables in PostgreSQL iceberg_catalog", query("SHOW TABLES FROM catalogdb.public"))

    if table_exists("catalogdb", "public", "iceberg_tables"):
        print_result(
            "Iceberg table metadata pointers in PostgreSQL",
            query(
                """
                SELECT catalog_name, table_namespace, table_name, metadata_location, previous_metadata_location
                FROM catalogdb.public.iceberg_tables
                ORDER BY table_namespace, table_name
                """
            ),
        )

    print_result(
        "Iceberg snapshots",
        query(
            """
            SELECT committed_at, snapshot_id, operation
            FROM iceberg.lab."store_sales$snapshots"
            ORDER BY committed_at
            """
        ),
    )


if __name__ == "__main__":
    main()
