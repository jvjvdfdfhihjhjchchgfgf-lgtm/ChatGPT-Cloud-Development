"""Persistent local task queue with per-item checkpoints and resumable runs.

The queue stores only local task metadata and JSON results. It never runs a
background daemon and does not claim that a Python process can survive OS kill.
"""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import uuid

from domain_schema import ModelError, Task


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class TaskStore:
    def __init__(self, path="build/tasks.sqlite"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("PRAGMA foreign_keys=ON")
            with db:
                db.execute("CREATE TABLE IF NOT EXISTS task_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
                db.execute("""
                    CREATE TABLE IF NOT EXISTS tasks (
                        task_id TEXT PRIMARY KEY,
                        task_type TEXT NOT NULL,
                        status TEXT NOT NULL,
                        payload TEXT NOT NULL,
                        progress REAL NOT NULL,
                        checkpoint TEXT NOT NULL,
                        retry_count INTEGER NOT NULL,
                        errors TEXT NOT NULL,
                        started_at TEXT,
                        completed_at TEXT,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                """)
                db.execute("""
                    CREATE TABLE IF NOT EXISTS task_results (
                        task_id TEXT NOT NULL,
                        item_key TEXT NOT NULL,
                        result TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        PRIMARY KEY (task_id, item_key),
                        FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE
                    )
                """)
                db.execute("INSERT OR REPLACE INTO task_meta VALUES ('schema_version', '1')")

    MAX_PAYLOAD_BYTES = 1_000_000

    def _connect(self):
        db = sqlite3.connect(self.path, timeout=30.0)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA busy_timeout=30000")
        db.execute("PRAGMA foreign_keys=ON")
        return db

    @classmethod
    def integrity_check(cls, path):
        """Read-only SQLite checks; a corrupted queue is never silently repaired."""
        path = Path(path)
        if not path.exists():
            raise ValueError(f"task database missing: {path}")
        try:
            with closing(sqlite3.connect(path)) as db:
                rows = db.execute("PRAGMA integrity_check").fetchall()
                fk_rows = db.execute("PRAGMA foreign_key_check").fetchall()
        except sqlite3.DatabaseError as exc:
            return {"ok": False, "error": f"corrupted task database: {exc}",
                    "notice": "Restore from a backup or delete the queue; do not run tasks on a broken store."}
        ok = len(rows) == 1 and rows[0][0] == "ok" and not fk_rows
        return {"ok": ok, "integrity_check": [list(row) for row in rows],
                "foreign_key_violations": [list(row) for row in fk_rows]}

    @staticmethod
    def _validate(task):
        try:
            Task.from_dict(task).to_dict()
        except ModelError as exc:
            raise ValueError(f"invalid task record: {exc}") from exc

    def _row_to_task(self, row):
        task = {
            "task_id": row["task_id"],
            "task_type": row["task_type"],
            "status": row["status"],
            "payload": json.loads(row["payload"]),
            "progress": row["progress"],
            "checkpoint": json.loads(row["checkpoint"]),
            "retry_count": row["retry_count"],
            "errors": json.loads(row["errors"]),
            "started_at": row["started_at"],
            "completed_at": row["completed_at"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "schema_version": 1,
        }
        self._validate(task)
        return task

    def create(self, task_type, payload):
        if not isinstance(task_type, str) or not task_type.strip():
            raise ValueError("task_type must be a non-empty string")
        if not isinstance(payload, dict):
            raise ValueError("payload must be an object")
        try:
            size = len(json.dumps(payload, ensure_ascii=False))
        except (TypeError, ValueError) as exc:
            raise ValueError("payload must be JSON-serializable") from exc
        if size > self.MAX_PAYLOAD_BYTES:
            raise ValueError(f"payload exceeds {self.MAX_PAYLOAD_BYTES} bytes")
        now = _now()
        task_id = "TASK-" + uuid.uuid4().hex
        task = {
            "task_id": task_id, "task_type": task_type, "status": "pending",
            "payload": payload, "progress": 0.0, "checkpoint": {"next_index": 0},
            "retry_count": 0, "errors": [], "started_at": None, "completed_at": None,
            "created_at": now, "updated_at": now, "schema_version": 1,
        }
        self._validate(task)
        with closing(self._connect()) as db, db:
            db.execute(
                "INSERT INTO tasks VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (task_id, task_type, "pending", json.dumps(payload, ensure_ascii=False),
                 0.0, json.dumps({"next_index": 0}), 0, "[]", None, None, now, now),
            )
        return task

    def load(self, task_id):
        with closing(self._connect()) as db:
            row = db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        if row is None:
            raise ValueError("unknown task")
        return self._row_to_task(row)

    def list(self, status=None, limit=100):
        if type(limit) is not int or not 1 <= limit <= 1000:
            raise ValueError("limit must be 1..1000")
        sql = "SELECT * FROM tasks"
        params = []
        if status is not None:
            if status not in {"pending", "running", "paused", "completed", "failed", "cancelled"}:
                raise ValueError("unknown task status")
            sql += " WHERE status=?"
            params.append(status)
        sql += " ORDER BY created_at DESC, task_id DESC LIMIT ?"
        params.append(limit)
        with closing(self._connect()) as db:
            return [self._row_to_task(row) for row in db.execute(sql, params).fetchall()]

    def stats(self):
        with closing(self._connect()) as db:
            rows = db.execute("SELECT status, COUNT(*) AS n FROM tasks GROUP BY status").fetchall()
            results = db.execute("SELECT COUNT(*) AS n FROM task_results").fetchone()["n"]
        return {"total": sum(row["n"] for row in rows), "by_status": {row["status"]: row["n"] for row in rows}, "result_rows": results}

    def results(self, task_id, limit=1000):
        if type(limit) is not int or not 1 <= limit <= 10000:
            raise ValueError("limit must be 1..10000")
        with closing(self._connect()) as db:
            rows = db.execute(
                "SELECT item_key, result, created_at FROM task_results WHERE task_id=? ORDER BY item_key LIMIT ?",
                (task_id, limit),
            ).fetchall()
        return [{"item_key": row["item_key"], "result": json.loads(row["result"]), "created_at": row["created_at"]} for row in rows]

    def cancel(self, task_id):
        task = self.load(task_id)
        if task["status"] == "completed":
            raise ValueError("completed task cannot be cancelled")
        now = _now()
        with closing(self._connect()) as db, db:
            db.execute("UPDATE tasks SET status='cancelled', updated_at=? WHERE task_id=?", (now, task_id))
        return self.load(task_id)

    def _set_running(self, task_id):
        task = self.load(task_id)
        now = _now()
        started = task["started_at"] or now
        with closing(self._connect()) as db, db:
            db.execute(
                "UPDATE tasks SET status='running', started_at=COALESCE(started_at, ?), updated_at=? WHERE task_id=?",
                (started, now, task_id),
            )

    def _fail(self, task_id, index, error):
        task = self.load(task_id)
        errors = task["errors"] + [error]
        checkpoint = dict(task["checkpoint"], next_index=index)
        now = _now()
        with closing(self._connect()) as db, db:
            db.execute(
                "UPDATE tasks SET status='failed', checkpoint=?, errors=?, updated_at=? WHERE task_id=?",
                (json.dumps(checkpoint, ensure_ascii=False), json.dumps(errors, ensure_ascii=False), now, task_id),
            )

    def _save_item(self, task_id, index, total, result):
        task = self.load(task_id)
        checkpoint = dict(task["checkpoint"], next_index=index + 1)
        progress = (index + 1) / total
        if not isinstance(result, (dict, list, str, int, float, bool)) and result is not None:
            raise ValueError("handler result must be JSON-compatible")
        try:
            encoded = json.dumps(result, ensure_ascii=False, sort_keys=True, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError("handler result must be JSON-compatible") from exc
        now = _now()
        with closing(self._connect()) as db, db:
            db.execute(
                "INSERT OR IGNORE INTO task_results VALUES (?,?,?,?)",
                (task_id, f"{index:08d}", encoded, now),
            )
            db.execute(
                "UPDATE tasks SET progress=?, checkpoint=?, updated_at=? WHERE task_id=?",
                (progress, json.dumps(checkpoint, ensure_ascii=False), now, task_id),
            )

    def _complete(self, task_id):
        now = _now()
        with closing(self._connect()) as db, db:
            row = db.execute("SELECT progress FROM tasks WHERE task_id=?", (task_id,)).fetchone()
            progress = 1.0 if row is None else max(1.0, row["progress"])
            db.execute(
                "UPDATE tasks SET status='completed', progress=?, completed_at=?, updated_at=? WHERE task_id=? AND status='running'",
                (progress, now, now, task_id),
            )
        return self.load(task_id)

    def run(self, task_id, handler, items=None):
        """Run or resume a task, saving results/checkpoint after each item.

        The handler is called as handler(item, index). Audit jobs are read-only;
        callers must provide their own transactional/idempotent behavior for any
        external side effects.
        """
        task = self.load(task_id)
        if task["status"] == "completed":
            return task
        if task["status"] == "cancelled":
            raise ValueError("cancelled task cannot run")
        if items is None:
            items = task["payload"].get("items", [task["payload"]])
        if not isinstance(items, list):
            raise ValueError("items must be a list")
        if not items:
            raise ValueError("at least one item is required")
        start = task["checkpoint"].get("next_index", 0)
        if type(start) is not int or not 0 <= start <= len(items):
            raise ValueError("invalid checkpoint")
        self._set_running(task_id)
        for index in range(start, len(items)):
            current = self.load(task_id)
            if current["status"] == "cancelled":
                return current
            try:
                result = handler(items[index], index)
                self._save_item(task_id, index, len(items), result)
            except Exception as exc:
                # A broken store (including sqlite3.DatabaseError) fails the task
                # loudly at the current checkpoint; it never continues silently.
                self._fail(task_id, index, f"{type(exc).__name__}: {exc}")
                raise
        return self._complete(task_id)
