"""SQL 카탈로그, 네임스페이스, transactions 테이블 생성."""
from __future__ import annotations

from pyiceberg.schema import Schema
from pyiceberg.types import (
    DoubleType,
    IntegerType,
    LongType,
    NestedField,
    StringType,
    TimestampType,
)

from _common import NAMESPACE, TABLE_IDENT, get_catalog


SCHEMA = Schema(
    NestedField(1, "txn_id", LongType(), required=True),
    NestedField(2, "store_id", IntegerType(), required=True),
    NestedField(3, "product", StringType(), required=True),
    NestedField(4, "qty", IntegerType(), required=True),
    NestedField(5, "price", DoubleType(), required=True),
    NestedField(6, "txn_ts", TimestampType(), required=True),
)


def main() -> None:
    catalog = get_catalog()

    if (NAMESPACE,) not in catalog.list_namespaces():
        catalog.create_namespace(NAMESPACE)
        print(f"created namespace: {NAMESPACE}")
    else:
        print(f"namespace already exists: {NAMESPACE}")

    if catalog.table_exists(TABLE_IDENT):
        print(f"table already exists: {TABLE_IDENT}")
        table = catalog.load_table(TABLE_IDENT)
    else:
        table = catalog.create_table(TABLE_IDENT, schema=SCHEMA)
        print(f"created table: {TABLE_IDENT}")

    print(f"\nlocation: {table.location()}")
    print(f"current_snapshot: {table.current_snapshot()}")
    print(f"\nschema:")
    for f in table.schema().fields:
        print(f"  id={f.field_id:>2}  {f.name:<10} {f.field_type!s:<12} required={f.required}")


if __name__ == "__main__":
    main()
