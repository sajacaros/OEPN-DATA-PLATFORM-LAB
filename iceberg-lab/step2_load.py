"""day1/day2 CSV를 두 번에 나눠 적재 — 스냅샷이 2개 생긴다."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pyarrow as pa

from _common import LAB_ROOT, TABLE_IDENT, get_catalog


CSV_TXN_IDS = {
    "sales_day1.csv": set(range(1000, 1020)),
    "sales_day2.csv": set(range(2000, 2015)),
}


def load_csv_as_arrow(path: Path, target_schema: pa.Schema) -> pa.Table:
    df = pd.read_csv(path, parse_dates=["txn_ts"])
    # 명시적으로 타깃 스키마에 맞춰 캐스팅 (Iceberg 스키마와 정확히 일치해야 한다)
    df["txn_id"] = df["txn_id"].astype("int64")
    df["store_id"] = df["store_id"].astype("int32")
    df["qty"] = df["qty"].astype("int32")
    df["price"] = df["price"].astype("float64")
    df["txn_ts"] = df["txn_ts"].astype("datetime64[us]")
    return pa.Table.from_pandas(df, schema=target_schema, preserve_index=False)


def main() -> None:
    catalog = get_catalog()
    table = catalog.load_table(TABLE_IDENT)
    arrow_schema = table.schema().as_arrow()
    existing_txn_ids = set()
    if table.current_snapshot() is not None:
        existing_txn_ids = set(table.scan().to_arrow().to_pandas()["txn_id"])

    for csv_name in ["sales_day1.csv", "sales_day2.csv"]:
        expected_txn_ids = CSV_TXN_IDS[csv_name]
        if expected_txn_ids.issubset(existing_txn_ids):
            start_id = min(expected_txn_ids)
            end_id = max(expected_txn_ids)
            print(f"skipped {csv_name:<20} txn_id {start_id}~{end_id} already present")
            continue

        path = LAB_ROOT / "data" / csv_name
        arrow_table = load_csv_as_arrow(path, arrow_schema)
        table.append(arrow_table)
        existing_txn_ids.update(expected_txn_ids)
        snap = table.current_snapshot()
        print(f"appended {csv_name:<20} rows={arrow_table.num_rows:>3}  snapshot_id={snap.snapshot_id}")

    print(f"\ntotal snapshots: {len(table.snapshots())}")
    total = table.scan().to_arrow().num_rows
    print(f"current row count: {total}")


if __name__ == "__main__":
    main()
