import tempfile
from pathlib import Path
import unittest

from task_store import TaskStore


class TaskStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "tasks.sqlite"

    def tearDown(self):
        self.tmp.cleanup()

    def test_create_persist_and_stats(self):
        store = TaskStore(self.path)
        task = store.create("audit", {"items": ["A", "B"]})
        reopened = TaskStore(self.path)
        loaded = reopened.load(task["task_id"])
        self.assertEqual(loaded["status"], "pending")
        self.assertEqual(loaded["payload"]["items"], ["A", "B"])
        self.assertEqual(reopened.stats()["total"], 1)

    def test_resume_after_failure_processes_each_item_once(self):
        store = TaskStore(self.path)
        task = store.create("audit", {"items": ["A", "B", "C"]})
        processed = []

        def failing(item, index):
            if item == "B":
                raise RuntimeError("simulated process interruption")
            processed.append(item)
            return {"item": item}

        with self.assertRaisesRegex(RuntimeError, "simulated process interruption"):
            store.run(task["task_id"], failing)
        failed = store.load(task["task_id"])
        self.assertEqual(failed["status"], "failed")
        self.assertEqual(failed["checkpoint"]["next_index"], 1)
        self.assertEqual(store.results(task["task_id"]), [{"item_key": "00000000", "result": {"item": "A"}, "created_at": store.results(task["task_id"])[0]["created_at"]}])

        reopened = TaskStore(self.path)

        def resumed(item, index):
            processed.append(item)
            return {"item": item}

        completed = reopened.run(task["task_id"], resumed)
        self.assertEqual(processed, ["A", "B", "C"])
        self.assertEqual(completed["status"], "completed")
        self.assertEqual(len(reopened.results(task["task_id"])), 3)
        self.assertEqual(completed["progress"], 1.0)

    def test_completed_task_is_idempotent(self):
        store = TaskStore(self.path)
        task = store.create("audit", {"items": ["A"]})
        calls = []
        store.run(task["task_id"], lambda item, index: calls.append(item) or {"ok": True})
        before = store.load(task["task_id"])
        store.run(task["task_id"], lambda item, index: calls.append(item) or {"ok": False})
        self.assertEqual(calls, ["A"])
        self.assertEqual(store.load(task["task_id"]), before)

    def test_cancel_prevents_run(self):
        store = TaskStore(self.path)
        task = store.create("audit", {"items": ["A"]})
        cancelled = store.cancel(task["task_id"])
        self.assertEqual(cancelled["status"], "cancelled")
        with self.assertRaisesRegex(ValueError, "cancelled"):
            store.run(task["task_id"], lambda item, index: {"ok": True})

    def test_invalid_task_arguments(self):
        store = TaskStore(self.path)
        with self.assertRaises(ValueError):
            store.create("", {})
        with self.assertRaises(ValueError):
            store.create("audit", [])
        with self.assertRaises(ValueError):
            store.load("missing")
        task = store.create("audit", {"items": []})
        with self.assertRaises(ValueError):
            store.run(task["task_id"], lambda item, index: {})

    def test_result_is_json_compatible(self):
        store = TaskStore(self.path)
        task = store.create("audit", {"items": ["A"]})
        with self.assertRaises(ValueError):
            store.run(task["task_id"], lambda item, index: object())
        self.assertEqual(store.load(task["task_id"])["status"], "failed")


if __name__ == "__main__":
    unittest.main()
