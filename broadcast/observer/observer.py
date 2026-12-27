"""PREREG-001 outside observer: what a viewer actually receives, recorded off-host.

Two steps, kept apart on purpose:

* ``observe`` runs anywhere outside the stream host (Leo's machine). At each sample it
  pulls a few seconds of the *public* stream, exactly as a viewer would, and writes one
  JSON line: wall-clock time (ET and UTC), whether the stream could be played, the HLS
  media sequence (proof the stream is advancing), a frame still, per-second perceptual
  hashes of the picture, and the audio level. It never reads the host's own log.

* ``match`` runs later, anywhere that has the observer's folder, the host's playout log
  and the approved assets. For each sample it asks: does the picture a viewer saw match
  the asset the host *says* it was playing at that time (allowing for stream latency)?
  The host's log is the claim; the observer's frames are the evidence.

Needs only Python 3.9+ and ffmpeg/ffprobe on PATH. For an X broadcast page, install
yt-dlp and pass ``--via yt-dlp`` so each sample resolves the live media URL first.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import http.cookiejar
import json
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
SCHEMA = "0.1"
HASH_W, HASH_H = 17, 16  # dHash: 256 bits from a 17x16 grey thumbnail
UA = "FutureRadio-OutsideObserver/0.1"


# ---------------------------------------------------------------- helpers

def _now() -> _dt.datetime:
    return _dt.datetime.now(ET)


def _iso(t: _dt.datetime) -> str:
    return t.isoformat(timespec="milliseconds")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dhash_frames(raw: bytes) -> list[str]:
    """Difference hashes ((W-1)*H bits), one per W x H grey frame in ``raw``."""
    n = HASH_W * HASH_H
    out = []
    for k in range(len(raw) // n):
        px = raw[k * n:(k + 1) * n]
        bits = 0
        for y in range(HASH_H):
            row = px[y * HASH_W:(y + 1) * HASH_W]
            for x in range(HASH_W - 1):
                bits = (bits << 1) | (1 if row[x] > row[x + 1] else 0)
        out.append(f"{bits:0{(HASH_W - 1) * HASH_H // 4}x}")
    return out


def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def _ffmpeg_hashes(src: str | Path, extra_in: list[str] | None = None, fps: float = 1.0,
                   timeout: float = 600) -> list[str]:
    cmd = ["ffmpeg", "-nostdin", "-v", "error", *(extra_in or []), "-i", str(src), "-map", "0:v:0",
           "-vf", f"fps={fps},scale={HASH_W}:{HASH_H}:flags=area,format=gray",
           "-f", "rawvideo", "-"]
    r = subprocess.run(cmd, capture_output=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode(errors="replace")[-400:])
    return dhash_frames(r.stdout)


# ---------------------------------------------------------------- stream access

class Source:
    """Resolves the public URL a viewer would play, with cookies (the HLS edge sets one)."""

    def __init__(self, url: str, via: str):
        self.url, self.via = url, via
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
        self.opener.addheaders = [("User-Agent", UA)]

    def _get(self, url: str, timeout: float = 15) -> tuple[str, str]:
        with self.opener.open(url, timeout=timeout) as r:
            return r.geturl(), r.read(2_000_000).decode("utf-8", errors="replace")

    def resolve(self) -> dict:
        """Return {'media_url', 'playlist': {...} or None} for this sample."""
        info: dict = {"page_url": self.url, "via": self.via}
        media = self.url
        if self.via == "yt-dlp":
            r = subprocess.run(["yt-dlp", "-g", "-f", "best", self.url], capture_output=True,
                               text=True, timeout=90)
            if r.returncode != 0 or not r.stdout.strip():
                raise RuntimeError("yt-dlp: " + (r.stderr.strip().splitlines() or ["no URL"])[-1][:300])
            media = r.stdout.strip().splitlines()[0]
        info["media_url_sha256"] = hashlib.sha256(media.encode()).hexdigest()[:16]
        info["playlist"] = None
        if ".m3u8" in urllib.parse.urlparse(media).path or media.endswith(".m3u8"):
            final, text = self._get(media)
            if "#EXT-X-STREAM-INF" in text:  # master: follow the first variant
                variant = next(l for l in text.splitlines() if l and not l.startswith("#"))
                media = urllib.parse.urljoin(final, variant)
                final, text = self._get(media)
            info["playlist"] = parse_media_playlist(text)
            media = final
        info["media_url"] = media
        return info

    def ffmpeg_cookie_args(self) -> list[str]:
        if not len(self.jar):
            return []
        lines = "".join(f"{c.name}={c.value}; path={c.path}; domain={c.domain};\n" for c in self.jar)
        return ["-cookies", lines]


def parse_media_playlist(text: str) -> dict:
    seq, target, segs = None, None, []
    for line in text.splitlines():
        if line.startswith("#EXT-X-MEDIA-SEQUENCE:"):
            seq = int(line.split(":", 1)[1])
        elif line.startswith("#EXT-X-TARGETDURATION:"):
            target = float(line.split(":", 1)[1])
        elif line and not line.startswith("#"):
            segs.append(line)
    return {"media_sequence": seq, "target_duration": target, "segments": len(segs),
            "last_segment": segs[-1] if segs else None,
            "ended": "#EXT-X-ENDLIST" in text}


# ---------------------------------------------------------------- observe

def sample(src: Source, out: Path, n: int, grab_s: float) -> dict:
    t0 = _now()
    rec: dict = {"schema_version": SCHEMA, "event": "sample", "n": n,
                 "at": _iso(t0), "at_utc": _iso(t0.astimezone(_dt.timezone.utc))}
    try:
        info = src.resolve()
    except Exception as e:  # unreachable is a finding, not a crash
        rec.update(playable=False, stage="resolve", error=str(e)[:400])
        return rec
    rec["source"] = {k: v for k, v in info.items() if k != "media_url"}
    with tempfile.TemporaryDirectory() as td:
        clip = Path(td) / "clip.ts"
        t_cap = _now()
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", *src.ffmpeg_cookie_args(),
               "-user_agent", UA, "-i", info["media_url"], "-t", f"{grab_s}",
               "-map", "0:v:0?", "-map", "0:a:0?", "-c", "copy", "-f", "mpegts", str(clip)]
        r = subprocess.run(cmd, capture_output=True, timeout=grab_s + 60)
        t_end = _now()
        rec["capture"] = {"started": _iso(t_cap), "ended": _iso(t_end),
                          "wall_s": round((t_end - t_cap).total_seconds(), 3)}
        if r.returncode != 0 or not clip.exists() or clip.stat().st_size == 0:
            rec.update(playable=False, stage="capture",
                       error=r.stderr.decode(errors="replace").strip()[-400:] or "empty capture")
            return rec
        rec["capture"]["bytes"] = clip.stat().st_size
        # What a decoder makes of it: stream description, decode errors, picture, sound
        pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                             "stream=codec_type,codec_name,profile,width,height,avg_frame_rate,sample_rate,channels",
                             "-show_entries", "format=duration", "-of", "json", str(clip)],
                            capture_output=True, text=True, timeout=60)
        try:
            probe = json.loads(pr.stdout or "{}")
        except json.JSONDecodeError:
            probe = {}
        rec["streams"] = probe.get("streams", [])
        rec["duration_s"] = float(probe.get("format", {}).get("duration", 0) or 0)
        dec = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(clip), "-af", "volumedetect",
                              "-f", "null", "-"], capture_output=True, text=True, timeout=120)
        errs = [l for l in dec.stderr.splitlines() if l.strip() and "volumedetect" not in l]
        rec["decode_errors"] = len(errs)
        vol = subprocess.run(["ffmpeg", "-nostdin", "-i", str(clip), "-map", "0:a:0?", "-af", "volumedetect",
                              "-f", "null", "-"], capture_output=True, text=True, timeout=120)
        mean = [l.split("mean_volume:")[1].strip() for l in vol.stderr.splitlines() if "mean_volume:" in l]
        rec["audio_mean_db"] = float(mean[0].split()[0]) if mean else None
        has_video = any(s.get("codec_type") == "video" for s in rec["streams"])
        rec["video_dhash_1fps"] = _ffmpeg_hashes(clip, timeout=120) if has_video else []
        if has_video:
            still = out / "frames" / f"{t0.strftime('%Y%m%dT%H%M%S')}-{n:05d}.jpg"
            still.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(clip), "-frames:v", "1",
                            "-q:v", "4", str(still)], timeout=60)
            if still.exists():
                rec["still"] = {"path": str(still.relative_to(out)), "sha256": _sha256(still)}
        rec["playable"] = has_video and rec["duration_s"] > 0.5
        rec["stage"] = "played" if rec["playable"] else "no_video"
    return rec


def observe(url: str, out: Path, interval: float, duration: float | None, grab_s: float,
            via: str, label: str) -> int:
    for tool in ["ffmpeg", "ffprobe"] + (["yt-dlp"] if via == "yt-dlp" else []):
        if not shutil.which(tool):
            print(f"missing {tool} on PATH", file=sys.stderr)
            return 2
    out.mkdir(parents=True, exist_ok=True)
    log = out / "observations.jsonl"
    stop = {"flag": False}
    signal.signal(signal.SIGINT, lambda *_: stop.__setitem__("flag", True))
    signal.signal(signal.SIGTERM, lambda *_: stop.__setitem__("flag", True))

    def write(rec: dict) -> None:
        with log.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    host = subprocess.run(["uname", "-a"], capture_output=True, text=True).stdout.strip()
    ffv = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.splitlines()[0]
    write({"schema_version": SCHEMA, "event": "observer_start", "at": _iso(_now()), "label": label,
           "url": url, "via": via, "interval_s": interval, "grab_s": grab_s, "duration_s": duration,
           "observer_machine": host, "ffmpeg": ffv,
           "note": "Off-host observation of the public stream. Not the host's log."})
    src = Source(url, via)
    t_start, n, last_seq = time.monotonic(), 0, None
    while not stop["flag"] and (duration is None or time.monotonic() - t_start < duration):
        t_s = time.monotonic()
        rec = sample(src, out, n, grab_s)
        seq = ((rec.get("source") or {}).get("playlist") or {}).get("media_sequence")
        if seq is not None and last_seq is not None:
            rec["advancing"] = seq > last_seq
        last_seq = seq if seq is not None else last_seq
        write(rec)
        print(f"{rec['at']}  #{n}  {rec.get('stage')}  seq={seq}  "
              f"audio={rec.get('audio_mean_db')}dB  errors={rec.get('decode_errors')}", flush=True)
        n += 1
        while not stop["flag"] and time.monotonic() - t_s < interval:
            time.sleep(0.5)
    write({"schema_version": SCHEMA, "event": "observer_stop", "at": _iso(_now()), "samples": n})
    return 0


# ---------------------------------------------------------------- match

def _parse_t(s: str) -> _dt.datetime:
    return _dt.datetime.fromisoformat(s)


def load_jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def match(obs_dir: Path, playout_log: Path, assets: Path, max_latency: float, threshold: int,
          out: Path | None, latency: float | None = None, tolerance: float = 4.0) -> dict:
    """Compare what the observer saw with what the host says it was playing."""
    samples = [r for r in load_jsonl(obs_dir / "observations.jsonl") if r.get("event") == "sample"]
    host = load_jsonl(playout_log)
    # Host claims: intervals of (wall start, wall end, asset as played, in-asset offset at start)
    claims = []
    seg_events = [r for r in host if r.get("event") in ("segment_start", "fallback_start")]
    run_end = next((_parse_t(r["at"]) for r in host if r.get("event") == "run_end"), None)
    for i, r in enumerate(seg_events):
        t0 = _parse_t(r["at"])
        t1 = _parse_t(seg_events[i + 1]["at"]) if i + 1 < len(seg_events) else (run_end or t0 + _dt.timedelta(seconds=float(r.get("length_s", 0))))
        claims.append({"start": t0, "end": t1, "asset": r["asset_sha256"], "event": r["event"],
                       "segment": r.get("segment"), "pass": r.get("pass"), "kind": r.get("kind")})
    outages = []
    o_start = None
    for r in host:
        if r.get("event") == "outage_start":
            o_start = _parse_t(r["at"])
        elif r.get("event") == "outage_end" and o_start:
            outages.append((o_start, _parse_t(r["at"])))
            o_start = None
    # Hash every claimed asset once, at 1 fps
    wanted = {c["asset"] for c in claims}
    by_digest: dict[str, Path] = {}
    for p in sorted(assets.rglob("*")):
        if p.is_file() and p.suffix.lower() in (".mp4", ".mov", ".mkv", ".ts", ".webm"):
            d = _sha256(p)
            if d in wanted:
                by_digest[d] = p
    hashes = {d: _ffmpeg_hashes(p) for d, p in by_digest.items()}

    def best_against(frames: list[str], t: _dt.datetime, c: dict, lat_lo: float, lat_hi: float):
        """Smallest dHash distance between the sample's frames and claim c's frames aired with
        a delay in [lat_lo, lat_hi]. Returns (distance, latency) or None."""
        hs = hashes.get(c["asset"])
        if not hs:
            return None
        best = None
        for k, oh in enumerate(frames):
            t_frame = t + _dt.timedelta(seconds=k)
            for j, ah in enumerate(hs):  # asset frame j aired at c.start + j
                aired = c["start"] + _dt.timedelta(seconds=j)
                if aired > c["end"]:
                    break
                latency = (t_frame - aired).total_seconds()
                if latency < lat_lo or latency > lat_hi:
                    continue
                d = hamming(oh, ah)
                if best is None or (d, abs(latency)) < (best[0], abs(best[1])):
                    best = (d, latency)
        return best

    # Pass 1: estimate one stream delay for the whole run from samples that match any claim
    # within [-1 s, max_latency]. A fixed --latency skips the estimate.
    if latency is None:
        found = []
        for s in samples:
            if not s.get("playable"):
                continue
            t = _parse_t((s.get("capture") or {}).get("started") or s["at"])
            lo = t - _dt.timedelta(seconds=max_latency)
            for c in claims:
                if c["start"] <= t and c["end"] >= lo:
                    b = best_against(s.get("video_dhash_1fps", []), t, c, -1, max_latency)
                    if b and b[0] <= threshold:
                        found.append(b[1])
        found.sort()
        est = found[len(found) // 2] if found else None
        latency_source = "estimated (median of matching samples)" if found else "not estimable"
    else:
        est, latency_source = latency, "given"

    # Pass 2: judge every sample at that one delay, +/- tolerance
    results, lat = [], []
    for s in samples:
        t = _parse_t((s.get("capture") or {}).get("started") or s["at"])
        res = {"n": s["n"], "at": s["at"], "observed": s.get("stage")}
        if not s.get("playable"):
            res["verdict"] = "not_playable"
            results.append(res)
            continue
        if est is None:
            res["verdict"] = "no_match_at_any_delay"
            results.append(res)
            continue
        t_aired = t - _dt.timedelta(seconds=est)
        claim = next((c for c in claims if c["start"] <= t_aired < c["end"]), None) or next(
            (c for c in claims if c["start"] - _dt.timedelta(seconds=tolerance) <= t_aired
             <= c["end"] + _dt.timedelta(seconds=tolerance)), None)
        if claim is None:
            res["verdict"] = "no_host_claim"
            results.append(res)
            continue
        res["claimed_asset"], res["claimed_segment"] = claim["asset"][:12], claim["segment"]
        if claim["asset"] not in hashes:
            res["verdict"] = "asset_missing"
            results.append(res)
            continue
        near = [c for c in claims if abs((c["start"] - t_aired).total_seconds()) <= tolerance
                or abs((c["end"] - t_aired).total_seconds()) <= tolerance or c is claim]
        scored = []
        for c in near:
            b = best_against(s.get("video_dhash_1fps", []), t, c, est - tolerance, est + tolerance)
            if b:
                scored.append((b[0], b[1], c))
        scored.sort(key=lambda x: (x[0], abs(x[1] - est)))
        if scored and scored[0][0] <= threshold:
            d, l, c = scored[0]
            res.update(distance=d, latency_s=round(l, 1), matched_asset=c["asset"][:12],
                       verdict="matches_host_log")
            if c is not claim:
                res["note"] = "matched the neighbouring segment at a boundary"
            lat.append(l)
        else:
            res["verdict"] = "mismatch"
            if scored:
                res["distance"] = scored[0][0]
        if any(a <= t <= b for a, b in outages):
            res["host_outage"] = True
        results.append(res)
    counts: dict[str, int] = {}
    for r in results:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    lat.sort()
    warnings = []
    if est is not None and est > 45:
        warnings.append(f"estimated stream delay {est:.0f} s is long for HLS; a host log that is wrong by a fixed offset looks the same as a long delay. Re-run with --latency set to a measured delay")
    for v in ("mismatch", "no_host_claim", "not_playable", "asset_missing", "no_match_at_any_delay"):
        if counts.get(v):
            warnings.append(f"{counts[v]} sample(s) {v}")
    summary = {"schema_version": SCHEMA, "warnings": warnings, "observations": str(obs_dir), "playout_log": str(playout_log),
               "playout_log_sha256": _sha256(playout_log), "samples": len(results), "counts": counts,
               "stream_delay_s": est, "stream_delay_source": latency_source, "tolerance_s": tolerance,
               "latency_s_median": sorted(lat)[len(lat) // 2] if lat else None,
               "threshold_bits": threshold, "max_latency_s": max_latency,
               "assets_found": len(by_digest), "assets_claimed": len(wanted), "results": results}
    if out:
        out.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    return summary


# ---------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="metaspn-observer",
                                 description="PREREG-001 outside observer: record the public stream off-host, then match it to the host's playout log")
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("observe", help="sample the public stream (run on a machine that is not the host)")
    o.add_argument("--url", required=True, help="public stream URL: an HLS .m3u8, or an X broadcast page with --via yt-dlp")
    o.add_argument("--out", required=True, type=Path, help="folder for observations.jsonl and stills")
    o.add_argument("--interval", type=float, default=60, help="seconds between samples (default 60)")
    o.add_argument("--duration", type=float, default=None, help="stop after this many seconds (default: until Ctrl-C)")
    o.add_argument("--grab", type=float, default=4, help="seconds pulled per sample (default 4)")
    o.add_argument("--via", choices=["direct", "yt-dlp"], default="direct")
    o.add_argument("--label", default="", help="free text, e.g. which stream this is")
    m = sub.add_parser("match", help="compare observations with the host's playout log")
    m.add_argument("--observations", required=True, type=Path)
    m.add_argument("--playout-log", required=True, type=Path)
    m.add_argument("--assets", required=True, type=Path)
    m.add_argument("--max-latency", type=float, default=90, help="largest stream delay to allow, seconds")
    m.add_argument("--threshold", type=int, default=40, help="largest dHash distance counted as the same picture (of 256)")
    m.add_argument("--latency", type=float, default=None, help="known stream delay in seconds (default: estimate it)")
    m.add_argument("--tolerance", type=float, default=4, help="seconds either side of the delay (default 4)")
    m.add_argument("--out", type=Path, default=None)
    a = ap.parse_args(argv)
    if a.cmd == "observe":
        return observe(a.url, a.out, a.interval, a.duration, a.grab, a.via, a.label)
    s = match(a.observations, a.playout_log, a.assets, a.max_latency, a.threshold, a.out, a.latency, a.tolerance)
    print(json.dumps({k: v for k, v in s.items() if k != "results"}, indent=1))
    return 0
