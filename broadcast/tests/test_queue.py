import json
import tempfile
import unittest
from pathlib import Path

from broadcast.queue.queue import add, load, set_status


class QueueTests(unittest.TestCase):
    def test_add_list_set_never_deletes(self) -> None:
        root = Path(tempfile.mkdtemp())
        r1 = add(root, "first", ["a", "b"], received_at="2026-12-19T20:00:00-05:00")
        r2 = add(root, "second", [], received_at="2026-12-19T20:05:00-05:00")
        self.assertEqual([r1["request_id"], r2["request_id"]], ["R-20261219-001", "R-20261219-002"])
        set_status(root, r1["request_id"], "done", "ok", task_index=0)
        set_status(root, r1["request_id"], "in_progress")
        self.assertEqual([r["request_id"] for r in load(root, "queued")], ["R-20261219-002"])
        r = json.loads((root / "broadcast/queue/requests/R-20261219-001.json").read_text())
        self.assertEqual(r["tasks"][0]["status"], "done")
        self.assertEqual([h["status"] for h in r["history"]], ["queued", "done", "in_progress"])
        with self.assertRaises(ValueError):
            set_status(root, r1["request_id"], "deleted")

    def test_due_and_missed_due(self) -> None:
        root = Path(tempfile.mkdtemp())
        r = add(root, "x", ["build"], received_at="2026-12-22T20:00:00-05:00")
        rid = r["request_id"]
        set_status(root, rid, "queued", "not started", task_index=0, due="2026-12-24T16:05:00-05:00")
        set_status(root, rid, "queued", "still not", task_index=0, due="2026-12-25T16:05:00-05:00")
        t = json.loads((root / f"broadcast/queue/requests/{rid}.json").read_text())["tasks"][0]
        self.assertEqual(t["due"], "2026-12-25T16:05:00-05:00")
        self.assertEqual(t["missed_due"], ["2026-12-24T16:05:00-05:00"])
        with self.assertRaises(ValueError):
            set_status(root, rid, "queued", due="tomorrow", task_index=0)
        with self.assertRaises(ValueError):
            set_status(root, rid, "queued", due="2026-12-24T16:05:00-05:00")


if __name__ == "__main__":
    unittest.main()
