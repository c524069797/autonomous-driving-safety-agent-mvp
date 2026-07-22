import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DB_PATH = Path(__file__).parent / "data" / "runs.db"


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, summary TEXT NOT NULL, result_json TEXT NOT NULL, created_at TEXT NOT NULL)")


def save_run(summary: str, result: dict[str, Any]) -> int:
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            "INSERT INTO runs (summary, result_json, created_at) VALUES (?, ?, ?)",
            (summary, json.dumps(result, ensure_ascii=False), datetime.now(timezone.utc).isoformat()),
        )
        return int(cursor.lastrowid)
