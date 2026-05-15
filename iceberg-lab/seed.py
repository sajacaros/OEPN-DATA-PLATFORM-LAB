"""샘플 매출 거래 CSV 3개 생성 (day1/day2/day3)."""
from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

PRODUCTS = ["espresso", "latte", "americano", "mocha", "matcha"]
STORES = [101, 102, 103]


def gen_batch(start_ts: datetime, n: int, start_id: int, with_discount: bool = False) -> pd.DataFrame:
    rng = random.Random(start_id)
    rows = []
    for i in range(n):
        row = {
            "txn_id": start_id + i,
            "store_id": rng.choice(STORES),
            "product": rng.choice(PRODUCTS),
            "qty": rng.randint(1, 5),
            "price": round(rng.uniform(3.0, 8.0), 2),
            "txn_ts": start_ts + timedelta(minutes=i * 7),
        }
        if with_discount:
            row["discount_rate"] = round(rng.uniform(0.0, 0.3), 2)
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    day1 = gen_batch(datetime(2026, 5, 10, 9, 0), n=20, start_id=1000)
    day2 = gen_batch(datetime(2026, 5, 11, 9, 0), n=15, start_id=2000)
    # day3는 schema evolution 이후에 적재 (discount_rate 포함)
    day3 = gen_batch(datetime(2026, 5, 12, 9, 0), n=10, start_id=3000, with_discount=True)

    for name, df in [("day1", day1), ("day2", day2), ("day3", day3)]:
        path = DATA_DIR / f"sales_{name}.csv"
        df.to_csv(path, index=False)
        print(f"wrote {path} ({len(df)} rows)")


if __name__ == "__main__":
    main()
