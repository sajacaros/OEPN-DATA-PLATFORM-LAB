"""Read the Trino-created Iceberg table from DuckDB through MinIO/S3."""
from __future__ import annotations

import duckdb

from scripts.trino_client import query, wait_for_trino


def table_path_from_catalog() -> str:
    wait_for_trino()
    rows = query(
        """
        SELECT metadata_location
        FROM catalogdb.public.iceberg_tables
        WHERE catalog_name = 'lab'
          AND table_namespace = 'lab'
          AND table_name = 'store_sales'
        """
    )
    if not rows.rows:
        raise RuntimeError("metadata pointer not found; run step3_create_data_product.py first")

    metadata_location = rows.rows[0][0]
    return metadata_location.rsplit("/metadata/", maxsplit=1)[0]


def main() -> None:
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    con.execute("INSTALL iceberg; LOAD iceberg;")
    con.execute("SET s3_region='us-east-1';")
    con.execute("SET s3_endpoint='localhost:9000';")
    con.execute("SET s3_access_key_id='minioadmin';")
    con.execute("SET s3_secret_access_key='minioadmin';")
    con.execute("SET s3_use_ssl=false;")
    con.execute("SET s3_url_style='path';")
    con.execute("SET unsafe_enable_version_guessing=true;")

    table_path = table_path_from_catalog()
    print("table path:", table_path)
    print("\n=== DuckDB reads Trino-created Iceberg table ===")
    print(
        con.sql(
            f"""
            SELECT region, count(*) AS product_groups, round(sum(revenue), 2) AS revenue
            FROM iceberg_scan('{table_path}', allow_moved_paths = true)
            GROUP BY region
            ORDER BY region
            """
        )
    )

    print("=== DuckDB sees Iceberg snapshots ===")
    print(con.sql(f"SELECT * FROM iceberg_snapshots('{table_path}')"))


if __name__ == "__main__":
    main()
