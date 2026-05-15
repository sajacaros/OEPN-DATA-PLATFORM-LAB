"""DuckDB iceberg 확장으로 PyIceberg가 쓴 테이블을 외부 엔진 입장에서 읽기."""
from __future__ import annotations

import duckdb

from _common import TABLE_IDENT, WAREHOUSE_DIR, get_catalog


def main() -> None:
    catalog = get_catalog()
    table = catalog.load_table(TABLE_IDENT)
    table_path = table.location().replace("file://", "")

    print(f"warehouse: {WAREHOUSE_DIR}")
    print(f"table path: {table_path}\n")

    con = duckdb.connect()
    con.execute("INSTALL iceberg; LOAD iceberg;")
    # PyIceberg SQL 카탈로그는 version-hint 파일을 안 만들기 때문에 DuckDB가 metadata 디렉토리를 직접 글로빙하게 허용
    con.execute("SET unsafe_enable_version_guessing = true;")

    # iceberg_scan: 테이블 루트를 가리키면 latest metadata를 자동으로 따라간다.
    sql = f"""
        SELECT store_id, COUNT(*) AS rows, ROUND(SUM(price * qty), 2) AS revenue
        FROM iceberg_scan('{table_path}', allow_moved_paths = true)
        GROUP BY store_id
        ORDER BY store_id
    """
    print("=== DuckDB가 본 매장별 매출 ===")
    print(con.sql(sql))

    # iceberg_snapshots: PyIceberg 없이도 스냅샷 메타데이터 확인 가능
    print("=== DuckDB iceberg_snapshots ===")
    print(con.sql(f"SELECT * FROM iceberg_snapshots('{table_path}')"))


if __name__ == "__main__":
    main()
