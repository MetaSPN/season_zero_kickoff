"""Offline tests for the PREREG-001 repository watcher (local git remotes only)."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from broadcast.watch.watcher import canonical_sha256, run

ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
           GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")


def sh(args, cwd):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True, env=ENV)


class WatcherTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.remote = self.tmp / "remote"
        self.remote.mkdir()
        sh(["git", "init", "-q", "-b", "main"], self.remote)
        (self.remote / "a.txt").write_text("one\n")
        sh(["git", "add", "."], self.remote)
        sh(["git", "commit", "-q", "-m", "first"], self.remote)
        self.root = self.tmp / "root"
        (self.root / "broadcast" / "watch").mkdir(parents=True)
        self.wl = self.root / "broadcast" / "watch" / "watchlist.json"
        self.wl.write_text(json.dumps({"schema_version": "0.1", "watchlist_id": "t", "sources": [
            {"source_id": "r", "label": "Remote", "kind": "git", "url": self.remote.as_uri()},
            {"source_id": "missing", "label": "Missing", "kind": "git", "url": (self.tmp / "nope").as_uri()}]}))
        self.cache = self.tmp / "cache"

    def delta(self, date, sid):
        return json.loads((self.root / "broadcast/watch/deltas" / date / f"{sid}.json").read_text())

    def test_baseline_no_change_then_new_developments(self) -> None:
        s1 = run(self.root, self.wl, "2026-12-19", self.cache, "2026-12-19T21:00:00Z")
        self.assertEqual({e["source_id"]: e["status"] for e in s1["sources"]}, {"r": "baseline", "missing": "observation_unavailable"})
        s2 = run(self.root, self.wl, "2026-12-20", self.cache, "2026-12-20T21:00:00Z")
        self.assertEqual(s2["sources"][0]["status"], "verified_no_change")
        (self.remote / "b.txt").write_text("two\n")
        sh(["git", "add", "."], self.remote)
        sh(["git", "commit", "-q", "-m", "second: add b"], self.remote)
        sh(["git", "branch", "draft"], self.remote)
        run(self.root, self.wl, "2026-12-21", self.cache, "2026-12-21T21:00:00Z")
        d = self.delta("2026-12-21", "r")
        self.assertEqual(d["status"], "new_developments")
        self.assertEqual([c["subject"] for c in d["new_commits"]], ["second: add b"])
        self.assertEqual(d["new_commits"][0]["files_changed"], [{"status": "A", "path": "b.txt"}])
        self.assertEqual([r["ref"] for r in d["refs_added"]], ["refs/heads/draft"])
        self.assertTrue(d["refs_moved"][0]["fast_forward"])

    def test_unavailable_keeps_no_state_and_hash_is_reproducible(self) -> None:
        run(self.root, self.wl, "2026-12-19", self.cache, "2026-12-19T21:00:00Z")
        self.assertFalse((self.root / "broadcast/watch/state/missing.json").exists())
        d = self.delta("2026-12-19", "r")
        h = d.pop("payload_sha256")
        self.assertEqual(h, canonical_sha256(d))


if __name__ == "__main__":
    unittest.main()
