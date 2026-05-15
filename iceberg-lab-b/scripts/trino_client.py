"""Tiny Trino REST client used by the Scenario B step scripts."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


TRINO_BASE_URL = os.environ.get("TRINO_BASE_URL", "http://localhost:18080").rstrip("/")
TRINO_URL = f"{TRINO_BASE_URL}/v1/statement"
TRINO_INFO_URL = f"{TRINO_BASE_URL}/v1/info"
HEADERS = {
    "X-Trino-User": "open-data-platform-lab",
    "X-Trino-Source": "iceberg-lab-b",
}


@dataclass
class QueryResult:
    columns: list[str]
    rows: list[list[Any]]


def wait_for_trino(timeout_s: int = 120) -> None:
    deadline = time.time() + timeout_s
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(TRINO_INFO_URL, timeout=3) as response:
                if response.status == 200:
                    query("SELECT 1")
                    return
        except Exception as exc:  # noqa: BLE001 - we want a simple readiness loop
            last_error = exc
        time.sleep(2)
    raise RuntimeError(f"Trino did not become ready within {timeout_s}s: {last_error}")


def query(sql: str) -> QueryResult:
    request = urllib.request.Request(
        TRINO_URL,
        data=sql.encode("utf-8"),
        headers=HEADERS,
        method="POST",
    )

    rows: list[list[Any]] = []
    columns: list[str] = []
    next_uri: str | None = None

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Cannot connect to Trino at {TRINO_BASE_URL}. Did you run step1_start.py? {exc}") from exc

    while True:
        if "error" in payload:
            error = payload["error"]
            message = error.get("message", str(error))
            raise RuntimeError(f"Trino query failed: {message}\nSQL:\n{sql}")

        if payload.get("columns") and not columns:
            columns = [col["name"] for col in payload["columns"]]

        if payload.get("data"):
            rows.extend(payload["data"])

        next_uri = payload.get("nextUri")
        if not next_uri:
            break

        with urllib.request.urlopen(next_uri, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))

    return QueryResult(columns=columns, rows=rows)


def scalar(sql: str) -> Any:
    result = query(sql)
    if not result.rows:
        return None
    return result.rows[0][0]


def print_result(title: str, result: QueryResult, max_rows: int = 30) -> None:
    print(f"\n=== {title} ===")
    if not result.columns:
        print("(statement ok)")
        return
    widths = [len(col) for col in result.columns]
    display_rows = result.rows[:max_rows]
    for row in display_rows:
        for idx, value in enumerate(row):
            widths[idx] = max(widths[idx], len(str(value)))

    header = " | ".join(col.ljust(widths[idx]) for idx, col in enumerate(result.columns))
    print(header)
    print("-+-".join("-" * width for width in widths))
    for row in display_rows:
        print(" | ".join(str(value).ljust(widths[idx]) for idx, value in enumerate(row)))
    if len(result.rows) > max_rows:
        print(f"... {len(result.rows) - max_rows} more rows")


def table_exists(catalog: str, schema: str, table: str) -> bool:
    escaped_schema = schema.replace("'", "''")
    escaped_table = table.replace("'", "''")
    count = scalar(
        f"""
        SELECT count(*)
        FROM {catalog}.information_schema.tables
        WHERE table_schema = '{escaped_schema}'
          AND table_name = '{escaped_table}'
        """
    )
    return bool(count)


def column_exists(catalog: str, schema: str, table: str, column: str) -> bool:
    escaped_schema = schema.replace("'", "''")
    escaped_table = table.replace("'", "''")
    escaped_column = column.replace("'", "''")
    count = scalar(
        f"""
        SELECT count(*)
        FROM {catalog}.information_schema.columns
        WHERE table_schema = '{escaped_schema}'
          AND table_name = '{escaped_table}'
          AND column_name = '{escaped_column}'
        """
    )
    return bool(count)
