"""Start PostgreSQL, MinIO, and Trino for Scenario B."""
from __future__ import annotations

import subprocess
from pathlib import Path

from scripts.trino_client import TRINO_BASE_URL, query, wait_for_trino, print_result


LAB_ROOT = Path(__file__).parent.resolve()


def main() -> None:
    print("starting docker compose services...")
    subprocess.run(["docker", "compose", "up", "-d"], cwd=LAB_ROOT, check=True)
    wait_for_trino()
    print("services are ready")
    print(f"Trino:  {TRINO_BASE_URL}")
    print("MinIO:  http://localhost:9001  (minioadmin / minioadmin)")
    print_result("Trino catalogs", query("SHOW CATALOGS"))


if __name__ == "__main__":
    main()
