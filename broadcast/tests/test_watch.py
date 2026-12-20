"""Offline tests for the PREREG-001 repository watcher (local git remotes only)."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from broadcast.watch import watcher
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
        self.commit("a.txt", "first")
        self.root = self.tmp / "root"
        (self.root / "broadcast" / "watch").mkdir(parents=True)
        self.wl = self.root / "broadcast" / "watch" / "watchlist.json"
        self.wl.write_text(json.dumps({"schema_version": "0.1", "watchlist_id": "t", "sources": [
            {"source_id": "r", "label": "Remote", "kind": "git", "url": self.remote.as_uri(),
             "instrumentation_paths": ["obs/"]},
            {"source_id": "missing", "label": "Missing", "kind": "git", "url": (self.tmp / "nope").as_uri()}]}))
        self.cache = self.tmp / "cache"

    def commit(self, path, msg):
        f = self.remote / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(msg + "\n")
        sh(["git", "add", "."], self.remote)
        sh(["git", "commit", "-q", "-m", msg], self.remote)

    def runs(self, date):
        return sorted((self.root / "broadcast/watch/observations" / date).iterdir())

    def obs(self, run_dir, sid):
        return json.loads((run_dir / f"{sid}.json").read_text())

    def daily(self, date):
        return {s["source_id"]: s for s in json.loads((self.root / "broadcast/watch/daily" / f"{date}.json").read_text())["sources"]}

    def test_baseline_no_change_then_new_developments(self) -> None:
        s1 = run(self.root, self.wl, "2026-12-19", self.cache, "2026-12-19T21:00:00Z")
        self.assertEqual({e["source_id"]: e["status"] for e in s1["sources"]}, {"r": "baseline", "missing": "observation_unavailable"})
        s2 = run(self.root, self.wl, "2026-12-20", self.cache, "2026-12-20T21:00:00Z")
        self.assertEqual(s2["sources"][0]["status"], "verified_no_change")
        self.commit("b.txt", "second: add b")
        sh(["git", "branch", "draft"], self.remote)
        run(self.root, self.wl, "2026-12-21", self.cache, "2026-12-21T21:00:00Z")
        d = self.obs(self.runs("2026-12-21")[0], "r")
        self.assertEqual(d["status"], "new_developments")
        self.assertEqual([c["subject"] for c in d["new_commits"]], ["second: add b"])
        self.assertEqual(d["new_commits"][0]["files_changed"], [{"status": "A", "path": "b.txt"}])
        self.assertEqual([r["ref"] for r in d["refs_added"]], ["refs/heads/draft"])
        self.assertTrue(d["refs_moved"][0]["fast_forward"])
        self.assertIn("does_not_observe", d["observation_boundary"])

    def test_same_day_rerun_preserves_both_runs(self) -> None:
        run(self.root, self.wl, "2026-12-19", self.cache, "2026-12-19T20:00:00Z")
        self.commit("c.txt", "third")
        run(self.root, self.wl, "2026-12-20", self.cache, "2026-12-20T15:00:00Z")
        run(self.root, self.wl, "2026-12-20", self.cache, "2026-12-20T16:00:00Z")
        runs = self.runs("2026-12-20")
        self.assertEqual(len(runs), 2)
        self.assertEqual([self.obs(r, "r")["status"] for r in runs], ["new_developments", "verified_no_change"])
        self.assertEqual(self.daily("2026-12-20")["r"]["status"], "new_developments")
        self.assertEqual([c["subject"] for c in self.daily("2026-12-20")["r"]["new_commits"]], ["third"])
        # identical timestamp still gets its own immutable run directory
        run(self.root, self.wl, "2026-12-20", self.cache, "2026-12-20T16:00:00Z")
        self.assertEqual(len(self.runs("2026-12-20")), 3)

    def test_failure_during_analysis_is_isolated(self) -> None:
        run(self.root, self.wl, "2026-12-19", self.cache, "2026-12-19T20:00:00Z")
        state_before = (self.root / "broadcast/watch/state/r.json").read_text()
        self.commit("d.txt", "fourth")
        with mock.patch.object(watcher, "_commit", side_effect=watcher.GitError("boom")):
            s = run(self.root, self.wl, "2026-12-20", self.cache, "2026-12-20T20:00:00Z")
        o = self.obs(self.runs("2026-12-20")[0], "r")
        self.assertEqual(o["status"], "observation_unavailable")
        self.assertEqual(o["failed_stage"], "analysis")
        self.assertEqual((self.root / "broadcast/watch/state/r.json").read_text(), state_before)
        self.assertEqual(s["completeness"], {"sources": 2, "observed": 0, "unavailable": 2})
        run(self.root, self.wl, "2026-12-20", self.cache, "2026-12-20T21:00:00Z")
        self.assertEqual([c["subject"] for c in self.obs(self.runs("2026-12-20")[1], "r")["new_commits"]], ["fourth"])

    def test_instrumentation_only_commits_are_not_research(self) -> None:
        run(self.root, self.wl, "2026-12-19", self.cache, "2026-12-19T20:00:00Z")
        self.commit("obs/2026-12-20.json", "watch output")
        run(self.root, self.wl, "2026-12-20", self.cache, "2026-12-20T20:00:00Z")
        o = self.obs(self.runs("2026-12-20")[0], "r")
        self.assertEqual(o["status"], "verified_no_change")
        self.assertFalse(o["research_change"])
        self.assertTrue(o["instrumentation_change"])
        self.assertEqual(o["new_commits"][0]["class"], "instrumentation")
        self.assertEqual(self.daily("2026-12-20")["r"]["research_commits"], 0)

    def test_receipts_are_hashed_and_chained(self) -> None:
        run(self.root, self.wl, "2026-12-19", self.cache, "2026-12-19T20:00:00Z", human_minutes=1.0)
        run(self.root, self.wl, "2026-12-20", self.cache, "2026-12-20T20:00:00Z")
        r1 = json.loads((self.runs("2026-12-19")[0] / "receipt.json").read_text())
        r2 = json.loads((self.runs("2026-12-20")[0] / "receipt.json").read_text())
        self.assertIsNone(r1["parent_receipt_sha256"])
        self.assertEqual(r2["parent_receipt_sha256"], r1["payload_sha256"])
        h = r2.pop("payload_sha256")
        self.assertEqual(h, canonical_sha256(r2))
        self.assertEqual(r1["cost"]["human_minutes"], 1.0)
        self.assertEqual(r1["outputs_observation_sha256"]["r"], self.obs(self.runs("2026-12-19")[0], "r")["payload_sha256"])
        for k in ("usd", "tokens", "cpu_seconds", "wall_clock_seconds", "storage_bytes", "measured_energy_joules", "human_minutes", "notes"):
            self.assertIn(k, r1["cost"])
        self.assertEqual(r2["per_source"][0]["cache"], "warm")

    def test_lock_blocks_concurrent_run(self) -> None:
        import fcntl
        state = self.root / "broadcast/watch/state"
        state.mkdir(parents=True, exist_ok=True)
        with open(state / ".lock", "w") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            with self.assertRaises(watcher.WatchLocked):
                run(self.root, self.wl, "2026-12-19", self.cache, "2026-12-19T20:00:00Z")
        self.assertFalse((self.root / "broadcast/watch/observations").exists())

    def test_capped_range_is_uncertain_not_instrumentation(self) -> None:
        run(self.root, self.wl, "2026-12-19", self.cache, "2026-12-19T20:00:00Z")
        sh(["git", "checkout", "-q", "-b", "bot"], self.remote)
        self.commit("obs/1.json", "watch output 1")
        self.commit("obs/2.json", "watch output 2")
        sh(["git", "checkout", "-q", "main"], self.remote)
        with mock.patch.object(watcher, "MAX_COMMITS", 1):
            run(self.root, self.wl, "2026-12-20", self.cache, "2026-12-20T20:00:00Z")
        o = self.obs(self.runs("2026-12-20")[0], "r")
        added = {x["ref"]: x for x in o["refs_added"]}["refs/heads/bot"]
        self.assertTrue(added["truncated"])
        self.assertEqual(added["class"], "uncertain")
        self.assertTrue(o["classification_uncertain"])
        self.assertEqual(o["status"], "new_developments")
        # uncapped, the same commits classify as instrumentation only
        self.assertEqual(added["class_counts"]["instrumentation"], 1)


if __name__ == "__main__":
    unittest.main()
