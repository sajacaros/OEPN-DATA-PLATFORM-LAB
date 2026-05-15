"""Remove Scenario B containers and volumes."""
from __future__ import annotations

import subprocess
from pathlib import Path


LAB_ROOT = Path(__file__).parent.resolve()


def main() -> None:
    subprocess.run(["docker", "compose", "down", "-v"], cwd=LAB_ROOT, check=True)
    print("removed Scenario B containers and volumes")


if __name__ == "__main__":
    main()
