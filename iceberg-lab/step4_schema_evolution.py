"""스키마 진화: discount_rate 컬럼 추가 → day3 적재 → 과거 스냅샷도 그대로 읽힘을 확인."""
from __future__ import annotations

import pandas as pd
import pyarrow as pa
from pyiceberg.types import DoubleType

from _common import LAB_ROOT, TABLE_IDENT, get_catalog


DAY3_TXN_IDS = set(range(3000, 3010))
PARTITION_DEMO_TXN_IDS = set(range(13000, 13010))


def main() -> None:
    catalog = get_catalog()
    table = catalog.load_table(TABLE_IDENT)

    if "discount_rate" not in {f.name for f in table.schema().fields}:
        with table.update_schema() as upd:
            upd.add_column("discount_rate", DoubleType(), doc="할인율 (0.0 ~ 1.0)")
        print("added column: discount_rate (DoubleType, optional)")
    else:
        print("column already exists: discount_rate")

    print("\n=== 진화 후 스키마 ===")
    for f in table.schema().fields:
        print(f"  id={f.field_id:>2}  {f.name:<14} {f.field_type!s:<12} required={f.required}")

    # day3 적재 (discount_rate 포함)
    arrow_schema = table.schema().as_arrow()
    df = pd.read_csv(LAB_ROOT / "data" / "sales_day3.csv", parse_dates=["txn_ts"])
    df["txn_id"] = df["txn_id"].astype("int64")
    df["store_id"] = df["store_id"].astype("int32")
    df["qty"] = df["qty"].astype("int32")
    df["price"] = df["price"].astype("float64")
    df["discount_rate"] = df["discount_rate"].astype("float64")
    df["txn_ts"] = df["txn_ts"].astype("datetime64[us]")
    existing_txn_ids = set(table.scan().to_arrow().to_pandas()["txn_id"])
    if DAY3_TXN_IDS.issubset(existing_txn_ids):
        print("\nskipped day3 append: txn_id 3000~3009 already present")
    else:
        arrow_table = pa.Table.from_pandas(df, schema=arrow_schema, preserve_index=False)
        table.append(arrow_table)
        print(f"\nappended day3: {arrow_table.num_rows} rows  snapshot_id={table.current_snapshot().snapshot_id}")

    # 현재 스냅샷에서 day1/day2의 옛 행은 discount_rate가 null로 채워져 읽힌다 — Iceberg가 메타데이터만으로 합쳐줌
    cur = table.scan().to_arrow().to_pandas()
    print(f"\n=== 현재 스냅샷 (모든 데이터) ===")
    print(f"rows={len(cur)}, columns={list(cur.columns)}")
    null_cnt = cur["discount_rate"].isna().sum()
    val_cnt = cur["discount_rate"].notna().sum()
    day3_cnt = cur["txn_id"].isin(DAY3_TXN_IDS).sum()
    demo_cnt = cur["txn_id"].isin(PARTITION_DEMO_TXN_IDS).sum()
    print(f"discount_rate: null={null_cnt} (day1+day2), 값있음={val_cnt}")
    print(f"  original day3 rows={day3_cnt}, partition demo rows={demo_cnt}")

    # 과거 스냅샷은 그 시점의 스키마로 읽힘 — 시간여행은 "그 시점 그대로"
    first = table.snapshots()[0]
    old = table.scan(snapshot_id=first.snapshot_id).to_arrow().to_pandas()
    print(f"\n=== 첫 스냅샷으로 시간여행 (당시 스키마 기준) ===")
    print(f"rows={len(old)}, columns={list(old.columns)}")
    print("→ 첫 스냅샷에는 discount_rate가 없음 (스키마 진화 전 시점)")


if __name__ == "__main__":
    main()
