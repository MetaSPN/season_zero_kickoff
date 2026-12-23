"""Playout from a run sheet (PREREG-001 M5, first build; the soak test on the stream host is still to come).

  python3 -m broadcast.playout run --sheet <sheet.json> --assets <dir> --sink-env FR_SINK --log <log.jsonl>
  python3 -m broadcast.playout run --sheet <sheet.json> --assets <dir> --sink-file out/check --log <log.jsonl> --max-segments 4

What it does:
- refuses to start unless the sheet validates (with Leo's approval unless --allow-unapproved, which is for private
  checks only), every asset file is found and hashes to its digest, and the fallback asset is present;
- keeps ONE sender process (ffmpeg -> RTMP or a file) open for the whole run, and feeds it one decoder per segment,
  so the stream connection is not dropped between segments;
- loops the whole sheet until stopped (or --passes N). Pass 1 logs each segment with its sheet kind; every later
  pass is logged as deliberate replay (kind "replay", with sheet_kind kept);
- if the sender dies, logs an outage, restarts it with backoff, and resumes the segment where it was (auto-restart);
- if a decoder fails, logs it and plays the fallback asset for the rest of that segment's slot;
- logs what was sent: one JSON line per event, with the stream title, sheet digest, pass, segment, asset digest,
  wall-clock start and stop.

The sink URL (which contains the stream key) is read from an environment variable and never written to the log.
This log is the host's own account. It is not evidence of what viewers received (that is the outside observer's job).
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import signal
import subprocess
import time
from pathlib import Path
from zoneinfo import ZoneInfo

from broadcast.runsheet.runsheet import canonical_digest, load_catalog, validate

TZ = ZoneInfo("America/New_York")
CHUNK = 1 << 16
ENCODE = ["-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency", "-pix_fmt", "yuv420p",
          "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30",
          "-g", "60", "-b:v", "2500k", "-maxrate", "2500k", "-bufsize", "5000k",
          "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "160k"]


def now() -> str:
    return _dt.datetime.now(TZ).isoformat(timespec="milliseconds")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def index_assets(assets: Path, wanted: set[str]) -> dict[str, Path]:
    """Hash every file under `assets` and return digest -> path for the digests the sheet wants."""
    found: dict[str, Path] = {}
    for p in sorted(assets.rglob("*")):
        if p.is_file():
            d = sha256_file(p)
            if d in wanted and d not in found:
                found[d] = p
    return found


class Log:
    def __init__(self, path: Path, base: dict):
        self.path, self.base = path, base
        path.parent.mkdir(parents=True, exist_ok=True)

    def __call__(self, event: str, **kw) -> None:
        rec = {"at": now(), "event": event, **self.base, **kw}
        with self.path.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())


class Sender:
    """The one long-lived process that holds the stream connection."""

    def __init__(self, sink_url: str | None, sink_file: Path | None, log: Log):
        self.sink_url, self.sink_file, self.log = sink_url, sink_file, log
        self.proc: subprocess.Popen | None = None
        self.n = 0

    def start(self) -> None:
        self.n += 1
        if self.sink_url:
            out = ["-c", "copy", "-f", "flv", self.sink_url]
        else:
            self.sink_file.parent.mkdir(parents=True, exist_ok=True)
            out = ["-c", "copy", "-f", "mpegts", f"{self.sink_file}.{self.n}.ts"]
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-fflags", "+genpts",
               "-f", "mpegts", "-i", "pipe:0", *out]
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.log("sender_start", sender=self.n)

    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def write(self, data: bytes) -> bool:
        try:
            self.proc.stdin.write(data)
            return True
        except (BrokenPipeError, OSError, ValueError):
            return False

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            try:
                self.proc.stdin.close()
            except OSError:
                pass
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()


def decode(path: Path, in_s: float, length_s: float, ts_offset: float) -> subprocess.Popen:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-re", "-ss", f"{in_s:.3f}",
           "-t", f"{length_s:.3f}", "-i", str(path), "-map", "0:v:0", "-map", "0:a:0?", *ENCODE,
           "-output_ts_offset", f"{ts_offset:.3f}", "-f", "mpegts", "pipe:1"]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)


def preflight(root: Path, sheet: dict, assets: Path, allow_unapproved: bool) -> tuple[dict, dict[str, Path]]:
    report = validate(sheet, load_catalog(root), require_approval=not allow_unapproved)
    if not report["valid"]:
        raise SystemExit("run sheet refused:\n  " + "\n  ".join(report["errors"]))
    wanted = {s["asset"]["sha256"] for s in sheet["segments"]} | {sheet["fallback"]["sha256"]}
    files = index_assets(assets, wanted)
    missing = sorted(wanted - set(files))
    if missing:
        raise SystemExit("asset files missing or not matching their digest: " + ", ".join(m[:12] + "…" for m in missing))
    return report, files


def run(root: Path, sheet_path: Path, assets: Path, log_path: Path, sink_url: str | None = None,
        sink_file: Path | None = None, sink_label: str = "", passes: int | None = None,
        max_segments: int | None = None, allow_unapproved: bool = False,
        kill_sender_after_s: float | None = None) -> dict:
    sheet = json.loads(sheet_path.read_text())
    report, files = preflight(root, sheet, assets, allow_unapproved)
    log = Log(log_path, {"stream": sheet["stream"]["title"], "sheet_id": sheet.get("sheet_id"),
                         "sheet_sha256": canonical_digest(sheet)})
    log("run_start", sink=sink_label, approved=sheet.get("approval") is not None, segments=len(sheet["segments"]))
    sender = Sender(sink_url, sink_file, log)
    sender.start()
    stop = {"flag": False}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(flag=True))
    signal.signal(signal.SIGINT, lambda *_: stop.update(flag=True))
    fb = sheet["fallback"]["sha256"]
    sent = 0.0  # programme seconds sent, for continuous timestamps
    played = outages = 0
    t_run = time.monotonic()
    killed = False
    pass_no = 0
    while not stop["flag"] and (passes is None or pass_no < passes):
        pass_no += 1
        for i, seg in enumerate(sheet["segments"]):
            if stop["flag"] or (max_segments is not None and played >= max_segments):
                break
            kind = seg["kind"] if pass_no == 1 else "replay"
            asset, in_s, remaining = seg["asset"]["sha256"], float(seg.get("in_s", 0)), float(seg["length_s"])
            base = {"pass": pass_no, "segment": i, "kind": kind, "sheet_kind": seg["kind"],
                    "planned_start_s": seg["start_s"], "length_s": seg["length_s"]}
            log("segment_start", asset_sha256=asset, **base)
            using = asset
            while remaining > 0.05 and not stop["flag"]:
                t0 = time.monotonic()
                dec = decode(files[using], in_s, remaining, sent)
                broke = False
                for chunk in iter(lambda: dec.stdout.read(CHUNK), b""):
                    if kill_sender_after_s is not None and not killed and time.monotonic() - t_run >= kill_sender_after_s:
                        sender.proc.kill()
                        sender.proc.wait()
                        killed = True
                        log("forced_restart", note="sender killed on purpose (soak test)", **base)
                    if not sender.write(chunk) or not sender.alive():
                        broke = True
                        break
                    if stop["flag"]:
                        break
                if broke:
                    dec.kill()
                dec.wait()
                done = time.monotonic() - t0
                in_s += done
                remaining -= done
                sent += done
                if broke:
                    outages += 1
                    out_at = time.monotonic()
                    log("outage_start", cause="sender_exited", asset_sha256=using, **base)
                    delay = 1.0
                    while not stop["flag"]:
                        time.sleep(delay)
                        sender.start()
                        time.sleep(0.5)
                        if sender.alive():
                            break
                        delay = min(delay * 2, 30.0)
                    gap = time.monotonic() - out_at
                    log("outage_end", outage_s=round(gap, 3), **base)
                    # the slot's clock kept running during the outage: skip what was missed
                    in_s += gap
                    remaining -= gap
                elif dec.returncode != 0 and using != fb and remaining > 0.05:
                    log("decoder_failed", asset_sha256=using, returncode=dec.returncode, **base)
                    using, in_s = fb, 0.0
                    log("fallback_start", asset_sha256=fb, **base)
                elif dec.returncode != 0:
                    break
            log("segment_end", asset_sha256=asset, played_asset_sha256=using, **base)
            played += 1
        if max_segments is not None and played >= max_segments:
            break
    sender.stop()
    summary = {"passes": pass_no, "segments_played": played, "outages": outages,
               "wall_s": round(time.monotonic() - t_run, 3), "programme_s_sent": round(sent, 3)}
    log("run_end", **summary)
    return summary
