"""Outside observer (PREREG-001): matching what a viewer saw against the host's playout log."""
import datetime as dt
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from broadcast.observer import observer as ob

ET = ZoneInfo("America/New_York")
pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")


def _asset(path: Path, src: str) -> str:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-t", "8",
                    "-c:v", "libx264", "-preset", "ultrafast", str(path)], check=True)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _setup(tmp: Path, delay: float, swap: bool = False):
    assets = tmp / "assets"
    assets.mkdir()
    a = _asset(assets / "a.mp4", "testsrc2=s=160x90:r=10")
    b = _asset(assets / "b.mp4", "mandelbrot=s=160x90:r=10")
    ha, hb = ob._ffmpeg_hashes(assets / "a.mp4"), ob._ffmpeg_hashes(assets / "b.mp4")
    t0 = dt.datetime(2026, 12, 28, 0, 0, tzinfo=ET)
    claims = [(a, 0), (b, 8)] if not swap else [(b, 0), (a, 8)]
    host = [{"at": (t0 + dt.timedelta(seconds=s)).isoformat(), "event": "segment_start",
             "asset_sha256": d, "segment": i, "pass": 1, "kind": "new", "length_s": 8}
            for i, (d, s) in enumerate(claims)]
    host.append({"at": (t0 + dt.timedelta(seconds=16)).isoformat(), "event": "run_end"})
    (tmp / "host.jsonl").write_text("\n".join(json.dumps(r) for r in host) + "\n")
    # What actually aired: a then b. The viewer sees it `delay` seconds later.
    aired = ha[:8] + hb[:8]
    obs = tmp / "obs"
    obs.mkdir()
    rows = []
    for n, s in enumerate([1, 4, 9, 12]):
        t = t0 + dt.timedelta(seconds=s + delay)
        rows.append({"event": "sample", "n": n, "at": t.isoformat(), "playable": True, "stage": "played",
                     "capture": {"started": t.isoformat()}, "video_dhash_1fps": aired[s:s + 3]})
    (obs / "observations.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return assets


def test_dhash_and_hamming():
    raw = bytes(range(256)) + bytes(16)
    (h,) = ob.dhash_frames(raw[:ob.HASH_W * ob.HASH_H])
    assert len(h) == 64 and ob.hamming(h, h) == 0


def test_match_agrees_with_true_log(tmp_path):
    assets = _setup(tmp_path, delay=5)
    s = ob.match(tmp_path / "obs", tmp_path / "host.jsonl", assets, 90, 40, None)
    assert s["counts"] == {"matches_host_log": 4}
    assert abs(s["stream_delay_s"] - 5) <= 1
    assert s["warnings"] == []


def test_match_catches_wrong_log_at_known_delay(tmp_path):
    assets = _setup(tmp_path, delay=5, swap=True)
    s = ob.match(tmp_path / "obs", tmp_path / "host.jsonl", assets, 90, 40, None, latency=5)
    assert s["counts"].get("mismatch", 0) >= 3
    assert s["warnings"]


def test_unreachable_stream_is_recorded_not_raised(tmp_path):
    src = ob.Source("http://127.0.0.1:9/live.m3u8", "direct")
    rec = ob.sample(src, tmp_path, 0, 1)
    assert rec["playable"] is False and rec["stage"] == "resolve"
