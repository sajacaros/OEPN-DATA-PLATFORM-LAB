"""모든 step에서 공유하는 카탈로그 설정."""
from __future__ import annotations

from pathlib import Path

from pyiceberg.catalog.sql import SqlCatalog

LAB_ROOT = Path(__file__).parent.resolve()
WAREHOUSE_DIR = LAB_ROOT / "warehouse"
CATALOG_DB = LAB_ROOT / "catalog.db"

NAMESPACE = "lab"
TABLE_NAME = "transactions"
TABLE_IDENT = f"{NAMESPACE}.{TABLE_NAME}"


def get_catalog() -> SqlCatalog:
    WAREHOUSE_DIR.mkdir(exist_ok=True)
    return SqlCatalog(
        "default",
        uri=f"sqlite:///{CATALOG_DB}",
        warehouse=f"file://{WAREHOUSE_DIR}",
    )
