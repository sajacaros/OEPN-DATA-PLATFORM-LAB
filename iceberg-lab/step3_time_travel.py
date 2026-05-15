"""snapshot 히스토리를 보고 과거 시점으로 시간여행."""
from __future__ import annotations

from datetime import datetime, timezone

from _common import TABLE_IDENT, get_catalog


def main() -> None:
    catalog = get_catalog()
    table = catalog.load_table(TABLE_IDENT)

    def summarize_by_store(df):
        df = df.assign(revenue=df["price"] * df["qty"])
        return df.groupby("store_id").agg(rows=("txn_id", "count"), revenue=("revenue", "sum"))

    snapshots = table.snapshots()
    print(f"snapshots = {len(snapshots)}\n")
    print(f"{'snapshot_id':<22} {'committed_at':<22} {'operation':<10}  rows")
    print("-" * 70)
    for s in snapshots:
        ts = datetime.fromtimestamp(s.timestamp_ms / 1000, tz=timezone.utc).isoformat(timespec="seconds")
        op = s.summary.operation.value if s.summary and s.summary.operation else "-"
        rows = table.scan(snapshot_id=s.snapshot_id).to_arrow().num_rows
        print(f"{s.snapshot_id:<22} {ts:<22} {op:<10}  {rows}")

    print("\n=== 현재(latest) 스냅샷에서 store_id별 합계 ===")
    cur = table.scan().to_arrow().to_pandas()
    print(summarize_by_store(cur))

    if len(snapshots) >= 2:
        first = snapshots[0]
        print(f"\n=== 첫 스냅샷({first.snapshot_id})으로 시간여행 ===")
        old = table.scan(snapshot_id=first.snapshot_id).to_arrow().to_pandas()
        print(summarize_by_store(old))


if __name__ == "__main__":
    main()
