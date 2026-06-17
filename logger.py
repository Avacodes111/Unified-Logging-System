import json
import uuid
import sqlite3
import time
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path

VALID_EVENTS = {
    "score_generated", "submission_received", "error_occurred",
    "user_authenticated", "session_started", "session_ended",
    "answer_stored", "sync_triggered", "api_called", "module_loaded",
}

DB_PATH = Path(__file__).parent / "logs.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id         TEXT PRIMARY KEY,
            module     TEXT NOT NULL,
            event      TEXT NOT NULL,
            timestamp  TEXT NOT NULL,
            payload    TEXT NOT NULL,
            created_at REAL NOT NULL
        )
    """)
    conn.commit()
    return conn


class UnifiedLogger:

    def __init__(self, module_name: str):
        self.module_name = module_name
        self._conn = connect()

    def log(self, event_type: str, payload: dict | None = None) -> dict:
        entry = self._build(event_type, payload or {})
        self._check(entry)
        self._save(entry)
        print(json.dumps(entry, indent=2))
        return entry

    def fetch(self, module: str | None = None, limit: int = 100) -> list[dict]:
        if module:
            rows = self._conn.execute(
                "SELECT * FROM logs WHERE module = ? ORDER BY created_at DESC LIMIT ?",
                (module, limit),
            ).fetchall()
        else:
            rows = self._conn.execute(
                "SELECT * FROM logs ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [self._parse(r) for r in rows]

    def _build(self, event_type: str, payload: dict) -> dict:
        return {
            "id": str(uuid.uuid4()),
            "module": self.module_name,
            "event": event_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": payload,
        }

    def _check(self, entry: dict):
        if entry["event"] not in VALID_EVENTS:
            print(json.dumps({"warning": "unknown_event", "event": entry["event"]}))
        try:
            json.dumps(entry["data"])
        except (TypeError, ValueError) as exc:
            entry["data"] = {"error": str(exc)}

    def _save(self, entry: dict):
        try:
            self._conn.execute(
                "INSERT INTO logs (id, module, event, timestamp, payload, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    entry["id"],
                    entry["module"],
                    entry["event"],
                    entry["timestamp"],
                    json.dumps(entry["data"]),
                    time.time(),
                ),
            )
            self._conn.commit()
        except sqlite3.Error as exc:
            print(json.dumps({"error": "save_failed", "detail": str(exc)}))

    @staticmethod
    def _parse(row) -> dict:
        return {
            "id": row["id"],
            "module": row["module"],
            "event": row["event"],
            "timestamp": row["timestamp"],
            "data": json.loads(row["payload"]),
        }


def watch(module_name: str, event_type: str):
    def decorator(func):
        logger = UnifiedLogger(module_name)

        @wraps(func)
        def wrapper(*args, **kwargs):
            logger.log(event_type, {"args": str(args), "kwargs": str(kwargs)})
            result = func(*args, **kwargs)
            logger.log(event_type, {"result": str(result)})
            return result
        return wrapper
    return decorator


evaluation_logger = UnifiedLogger("evaluation")
submission_logger = UnifiedLogger("submission")
auth_logger       = UnifiedLogger("auth")