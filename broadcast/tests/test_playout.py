import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from broadcast.playout.playout import run, sha256_file
from broadcast.runsheet.runsheet import fill, load_catalog


def _asset(path: Path, colour: str, freq: int) -> None:
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-f", "lavfi", "-i", f"color=c={colour}:s=320x180:r=30:d=4",
                    "-f", "lavfi", "-i", f"sine=frequency={freq}:duration=4",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(path)], check=True)


def _probe_s(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
class PlayoutTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.assets = self.root / "assets"
        self.assets.mkdir()
        _asset(self.assets / "a.mp4", "red", 440)
        _asset(self.assets / "b.mp4", "blue", 660)
        self.a, self.b = sha256_file(self.assets / "a.mp4"), sha256_file(self.assets / "b.mp4")
        cat = {"approved": [{"title": "A", "duration_s": 4, "sha256": self.a},
                            {"title": "B", "duration_s": 4, "sha256": self.b}], "awaiting_approval": []}
        (self.root / "broadcast/catalog").mkdir(parents=True)
        (self.root / "broadcast/catalog/reuse-tier.json").write_text(json.dumps(cat))

    def _sheet(self, rotation, title) -> Path:
        s = fill("2026-12-29", title, rotation, load_catalog(self.root))
        p = self.root / f"{title}.json"
        p.write_text(json.dumps(s))
        return p

    def _log(self, p: Path) -> list[dict]:
        return [json.loads(x) for x in p.read_text().splitlines()]

    def test_two_sheets_same_code_and_refusals(self) -> None:
        logs = []
        for title, rot in (("Sheet A", [self.a, self.b]), ("Sheet B", [self.b, self.a])):
            log = self.root / f"{title}.jsonl"
            summary = run(self.root, self._sheet(rot, title), self.assets, log,
                          sink_file=self.root / "out" / title, max_segments=3, allow_unapproved=True)
            self.assertEqual(summary["segments_played"], 3)
            self.assertEqual(summary["outages"], 0)
            ev = self._log(log)
            starts = [e for e in ev if e["event"] == "segment_start"]
            self.assertEqual([e["asset_sha256"] for e in starts], rot + rot[:1])
            self.assertEqual([e["kind"] for e in starts], ["approved", "approved", "replay"])
            self.assertGreater(_probe_s(self.root / "out" / f"{title}.1.ts"), 10.0)
            logs.append(ev)
        self.assertNotEqual(logs[0][0]["sheet_sha256"], logs[1][0]["sheet_sha256"])
        # an unapproved sheet is refused on the public path, and a missing file is refused before anything is sent
        with self.assertRaises(SystemExit):
            run(self.root, self._sheet([self.a, self.b], "Sheet C"), self.assets, self.root / "c.jsonl",
                sink_file=self.root / "out" / "c", max_segments=1)
        (self.assets / "b.mp4").unlink()
        with self.assertRaises(SystemExit):
            run(self.root, self._sheet([self.b], "Sheet D"), self.assets, self.root / "d.jsonl",
                sink_file=self.root / "out" / "d", max_segments=1, allow_unapproved=True)

    def test_forced_restart_is_logged_and_recovered(self) -> None:
        log = self.root / "r.jsonl"
        summary = run(self.root, self._sheet([self.a, self.b], "Restart"), self.assets, log,
                      sink_file=self.root / "out" / "r", max_segments=3, allow_unapproved=True,
                      kill_sender_after_s=2.0)
        self.assertEqual(summary["outages"], 1)
        ev = [e["event"] for e in self._log(log)]
        for name in ("forced_restart", "outage_start", "outage_end"):
            self.assertIn(name, ev)
        self.assertEqual(ev.count("sender_start"), 2)
        self.assertEqual(ev.count("segment_end"), 3)
        self.assertTrue((self.root / "out" / "r.2.ts").exists())


if __name__ == "__main__":
    unittest.main()
