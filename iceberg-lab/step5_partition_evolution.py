"""파티션 진화: store_id로 파티션 추가 → 같은 데이터 재적재 → 신/구 파일 비교."""
from __future__ import annotations

import pandas as pd
import pyarrow as pa
from pyiceberg.transforms import IdentityTransform

from _common import LAB_ROOT, TABLE_IDENT, get_catalog


PARTITION_DEMO_TXN_IDS = set(range(13000, 13010))


def main() -> None:
    catalog = get_catalog()
    table = catalog.load_table(TABLE_IDENT)

    print("=== 진화 전 partition spec ===")
    print(table.spec())

    if not any(f.name == "store_id" for f in table.spec().fields):
        with table.update_spec() as upd:
            upd.add_field("store_id", IdentityTransform(), partition_field_name="store_id")
        print("\nadded partition field: store_id (identity)")
    else:
        print("\npartition field already exists: store_id")

    print("\n=== 진화 후 partition spec ===")
    print(table.spec())

    # 같은 day3 데이터를 한 번 더 적재 (이번엔 새 spec으로 쓰여진다)
    arrow_schema = table.schema().as_arrow()
    df = pd.read_csv(LAB_ROOT / "data" / "sales_day3.csv", parse_dates=["txn_ts"])
    df["txn_id"] = (df["txn_id"].astype("int64") + 10_000)  # PK 충돌 회피 (Iceberg는 PK 강제는 아님)
    df["store_id"] = df["store_id"].astype("int32")
    df["qty"] = df["qty"].astype("int32")
    df["price"] = df["price"].astype("float64")
    df["discount_rate"] = df["discount_rate"].astype("float64")
    df["txn_ts"] = df["txn_ts"].astype("datetime64[us]")
    existing_txn_ids = set(table.scan().to_arrow().to_pandas()["txn_id"])
    if PARTITION_DEMO_TXN_IDS.issubset(existing_txn_ids):
        print("\nskipped new-spec append: txn_id 13000~13009 already present")
    else:
        arrow_table = pa.Table.from_pandas(df, schema=arrow_schema, preserve_index=False)
        table.append(arrow_table)
        print(f"\nappended {arrow_table.num_rows} rows with new spec")

    # 데이터 파일 단위로 spec_id 확인 — 오래된 파일은 spec_id=0, 새 파일은 spec_id=1
    print("\n=== 데이터 파일별 partition spec ===")
    files = list(table.scan().plan_files())
    print(f"total files = {len(files)}")
    for i, t in enumerate(files):
        f = t.file
        # partition은 PyIceberg Record — spec_id=1 파일의 store_id 값을 직접 꺼낸다
        spec = table.specs()[f.spec_id]
        part_vals = {pf.name: f.partition[idx] for idx, pf in enumerate(spec.fields)}
        print(f"  file[{i}]: spec_id={f.spec_id}  rows={f.record_count}  partition={part_vals}")


if __name__ == "__main__":
    main()
