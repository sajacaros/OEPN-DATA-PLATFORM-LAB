"""Remove Scenario C action write-back table."""
from __future__ import annotations

from scripts.trino_client import query, wait_for_trino


def main() -> None:
    wait_for_trino()
    query("DROP TABLE IF EXISTS postgresql.public.store_action_log")
    print("removed postgresql.public.store_action_log")


if __name__ == "__main__":
    main()

