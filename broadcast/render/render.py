"""Segment renderers (PREREG-001 M4). No paid services: PIL cards + ffmpeg, deterministic.

  python3 -m broadcast.render updates     --root . --date 2026-12-24 --out DIR
  python3 -m broadcast.render board       --root . --date 2026-12-24 --out DIR
  python3 -m broadcast.render convergence --root . --date 2026-12-24 --out DIR
  python3 -m broadcast.render program     --root . --template broadcast/render/templates/day.json --date 2026-12-29 --out DIR

Every rendered MP4 gets a manifest beside it (inputs with sha256, renderer version, duration, output
sha256). The same inputs give the same bytes. Rendered segments are *new* programming: they enter
broadcast/catalog/reuse-tier.json only as "awaiting_approval" (``propose``), and a run sheet that uses
them validates for air only after Leo approves them.

Rules carried from PREREG-001:
- updates: every watched source is shown as changed, unchanged or unknown. Only events that are in the
  ledger (that is, reviewed, M2) count. A source with no reviewed event for the date is shown as
  unknown, and unknown never satisfies the repository-update obligation.
- convergence (§6): J(t) is the mean pairwise Jaccard overlap of the watched systems' question
  footprints over a rolling 7-day window, from reviewed changed events only, excluding
  self-observation. With fewer than two active systems J(t) is "not computable" and is shown as a gap,
  never as zero. Φ(t) is shown only when relationships between watched systems exist. K(t) is not
  defined yet and is not drawn.
- Real people are named as sources only. Nothing is drawn of them, and nothing is voiced.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

RENDERER_VERSION = "m4-0.1"
W, H, FPS = 1280, 720, 30
BG, FG, DIM, ACCENT = (14, 17, 22), (236, 238, 240), (140, 148, 158), (242, 178, 62)
COLORS = {"changed": (242, 178, 62), "unchanged": (120, 200, 150), "unknown": (226, 96, 96)}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_M = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
STATION = "FUTURE RADIO · LIVE OBSERVATION"


# ------------------------------------------------------------------ helpers
def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _jsonl(p: Path) -> list[dict[str, Any]]:
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def _font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_M if mono else (FONT_B if bold else FONT), size)


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _card(title: str, kicker: str, footer: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 6], fill=ACCENT)
    d.text((64, 36), STATION, font=_font(18, bold=True), fill=ACCENT)
    d.text((64, 66), kicker, font=_font(18), fill=DIM)
    d.text((64, 100), title, font=_font(40, bold=True), fill=FG)
    for i, line in enumerate(_wrap(d, footer, _font(15), W - 128)[:2]):
        d.text((64, H - 56 + i * 20), line, font=_font(15), fill=DIM)
    return im, d


def _encode(cards: list[tuple[Image.Image, float]], out: Path) -> float:
    """Each card shown for its seconds; silent stereo AAC track so segments concatenate cleanly."""
    tmp = Path(tempfile.mkdtemp(prefix="fr-render-"))
    try:
        lst = []
        for i, (im, secs) in enumerate(cards):
            p = tmp / f"c{i:03d}.png"
            im.save(p, optimize=False)
            lst.append(f"file '{p}'\nduration {secs}")
        lst.append(f"file '{tmp / f'c{len(cards) - 1:03d}.png'}'")  # concat demuxer needs the last file twice
        (tmp / "list.txt").write_text("\n".join(lst) + "\n")
        total = sum(s for _, s in cards)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
               "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
               "-t", f"{total}", "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "23", "-threads", "1", "-g", str(FPS * 2), "-c:a", "aac", "-b:a", "96k",
               "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact",
               "-map_metadata", "-1", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
        return total
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _write(kind: str, date: str, cards: list[tuple[Image.Image, float]], inputs: list[Path], root: Path,
           out_dir: Path, facts: dict[str, Any]) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    mp4 = out_dir / f"{kind}-{date}.mp4"
    dur = _encode(cards, mp4)
    man = {
        "schema_version": "0.1", "renderer": f"broadcast.render.{kind}", "renderer_version": RENDERER_VERSION,
        "kind": kind, "date": date, "file": mp4.name, "sha256": sha256_file(mp4), "duration_s": int(round(dur)),
        "inputs": [{"path": p.resolve().relative_to(root.resolve()).as_posix(), "sha256": sha256_file(p)} for p in inputs],
        "facts": facts,
        "tier": "observation", "sheet_kind": "new", "approval": "awaiting_approval",
    }
    (out_dir / f"{kind}-{date}.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n")
    return man


def _sources(root: Path) -> list[dict[str, Any]]:
    return json.loads((root / "broadcast/watch/watchlist.json").read_text())["sources"]


def _mapping(root: Path) -> dict[str, Any]:
    return json.loads((root / "broadcast/mapping/sources.json").read_text())["sources"]


def _watch_events(root: Path) -> dict[tuple[str, str], dict[str, Any]]:
    """Reviewed (in-ledger) watch events keyed by (date, source_id)."""
    out = {}
    for e in _jsonl(root / "chronology/events.jsonl"):
        eid = e.get("event_id", "")
        if eid.startswith("evt-watch-") and len(eid) > 19 and eid[10:18].isdigit() and eid[18] == "-":
            d = eid[10:18]
            out[(f"{d[:4]}-{d[4:6]}-{d[6:]}", eid[19:])] = e
    return out


def _outcome(ev: dict[str, Any] | None) -> str:
    if ev is None or ev.get("verification_status") == "dormant_observation_unavailable":
        return "unknown"
    return "changed" if ev.get("claim_type") == "source_reported" else "unchanged"


# ------------------------------------------------------------------ updates
def render_updates(root: Path, date: str, out_dir: Path) -> dict[str, Any]:
    root = Path(root)
    evs = _watch_events(root)
    mapping = _mapping(root)
    rows = []
    for s in _sources(root):
        ev = evs.get((date, s["source_id"]))
        rows.append({"source_id": s["source_id"], "label": s.get("label", s["source_id"]), "outcome": _outcome(ev),
                     "event_id": ev["event_id"] if ev else None, "summary": ev["summary"] if ev else None,
                     "self": bool(mapping.get(s["source_id"], {}).get("self_observation"))})
    counts = {k: sum(r["outcome"] == k for r in rows) for k in ("changed", "unchanged", "unknown")}
    foot = ("Observed through git only: refs and default-branch commits. Changed means activity, not a verified result. "
            "Unknown is not unchanged. Only reviewed ledger events are shown.")
    im, d = _card("Watched researchers: what moved", f"Repository watch · {date}", foot)
    y = 180
    for r in rows:
        c = COLORS[r["outcome"]]
        d.rounded_rectangle([64, y, 230, y + 40], radius=8, fill=c)
        d.text((80, y + 9), r["outcome"].upper(), font=_font(18, bold=True), fill=BG)
        d.text((252, y + 2), r["label"] + ("  (this station)" if r["self"] and "this repository" not in r["label"] else ""), font=_font(22, bold=True), fill=FG)
        d.text((252, y + 30), r["event_id"] or "no reviewed observation for this date", font=_font(14, mono=True), fill=DIM)
        y += 78
    d.text((64, y + 6), f"{counts['changed']} changed · {counts['unchanged']} unchanged · {counts['unknown']} unknown",
           font=_font(20), fill=DIM)
    cards = [(im, 20.0)]
    for r in rows:
        if r["outcome"] != "changed":
            continue
        im2, d2 = _card(r["label"], f"Changed · {date}", "Commit subjects are quoted as the source wrote them, not checked. "
                        + ("This is the station's own repository: never counted as convergence." if r["self"] else ""))
        yy = 190
        for line in _wrap(d2, r["summary"] or "", _font(24), W - 128)[:12]:
            d2.text((64, yy), line, font=_font(24), fill=FG)
            yy += 36
        cards.append((im2, 12.0))
    inputs = [root / "chronology/events.jsonl", root / "broadcast/watch/watchlist.json", root / "broadcast/mapping/sources.json"]
    return _write("updates", date, cards, inputs, root, out_dir, {"rows": rows, "counts": counts})


# ------------------------------------------------------------------ open-problems board
def render_board(root: Path, date: str, out_dir: Path) -> dict[str, Any]:
    root = Path(root)
    idx = json.loads((root / "open-questions/index.json").read_text())["questions"]
    end = dt.date.fromisoformat(date)
    start = end - dt.timedelta(days=6)
    week: dict[str, int] = {}
    for e in _jsonl(root / "chronology/events.jsonl"):
        t = (e.get("first_documented_at") or e.get("recorded_at") or "")[:10]
        try:
            day = dt.date.fromisoformat(t)
        except ValueError:
            continue
        if not (start <= day <= end):
            continue
        if e.get("event_id", "").startswith("evt-watch-") and _outcome(e) != "changed":
            continue
        for q in e.get("question_ids", []):
            week[q] = week.get(q, 0) + 1
    rows = [{"question_id": q["question_id"], "title": q["title"], "category": q["category"], "status": q["status"],
             "status_checked_at": q.get("status_checked_at"), "events_7d": week.get(q["question_id"], 0)} for q in idx]
    im, d = _card("The open problems board", f"Q-001 … Q-{len(rows):03d} · week ending {date}",
                  "Status is the ledger's, as last checked. 'Events, 7 days' counts ledger entries linked to the question "
                  "(watch events only when the source changed). A count is attention, not progress.")
    d.text((64, 170), "QUESTION", font=_font(14, bold=True), fill=DIM)
    d.text((880, 170), "STATUS", font=_font(14, bold=True), fill=DIM)
    d.text((1090, 170), "EVENTS, 7 DAYS", font=_font(14, bold=True), fill=DIM)
    y = 198
    for r in rows:
        d.line([64, y - 6, W - 64, y - 6], fill=(40, 46, 54), width=1)
        d.text((64, y), r["question_id"], font=_font(20, bold=True, mono=True), fill=ACCENT)
        title = _wrap(d, r["title"], _font(20), 680)
        d.text((170, y), title[0] + (" …" if len(title) > 1 else ""), font=_font(20), fill=FG)
        d.text((170, y + 28), r["category"].replace("_", " "), font=_font(14), fill=DIM)
        d.text((880, y), r["status"].replace("_", " "), font=_font(20), fill=FG)
        d.text((880, y + 28), f"checked {r['status_checked_at'] or 'unknown'}", font=_font(14), fill=DIM)
        d.text((1090, y), str(r["events_7d"]), font=_font(24, bold=True), fill=FG)
        y += 70
    inputs = [root / "open-questions/index.json", root / "chronology/events.jsonl"]
    return _write("board", date, [(im, 30.0)], inputs, root, out_dir, {"rows": rows, "window": [start.isoformat(), date]})


# ------------------------------------------------------------------ convergence
def convergence_series(root: Path, date: str, days: int = 14) -> list[dict[str, Any]]:
    root = Path(root)
    evs = _watch_events(root)
    mapping = _mapping(root)
    watched = [s["source_id"] for s in _sources(root) if not mapping.get(s["source_id"], {}).get("self_observation")]
    rels = _jsonl(root / "chronology/relationships.jsonl")
    claim_of = {sid: mapping.get(sid, {}).get("claim_id") for sid in watched}
    end = dt.date.fromisoformat(date)
    out = []
    for k in range(days - 1, -1, -1):
        t = end - dt.timedelta(days=k)
        lo = t - dt.timedelta(days=6)
        foot: dict[str, set[str]] = {}
        updates = 0
        observed_days = 0
        for (d, sid), e in evs.items():
            day = dt.date.fromisoformat(d)
            if sid not in watched or not (lo <= day <= t):
                continue
            observed_days += 1
            if _outcome(e) == "changed":
                updates += 1
                foot.setdefault(sid, set()).update(e.get("question_ids", []))
                foot[sid].add(e["claim_id"])
        active = sorted(s for s, f in foot.items() if f)
        if len(active) >= 2:
            pairs = [(a, b) for i, a in enumerate(active) for b in active[i + 1:]]
            j = sum(len(foot[a] & foot[b]) / len(foot[a] | foot[b]) for a, b in pairs) / len(pairs)
            j = round(j, 4)
        else:
            j = None
        claims = {c for c in claim_of.values() if c}
        new_rels = [r for r in rels if r.get("source_claim_id") in claims and r.get("target_claim_id") in claims]
        conv = sum(r.get("relationship_type") in ("same_under_assumptions", "partial_overlap", "independent_rediscovery") for r in new_rels)
        spec = sum(r.get("relationship_type") == "specialization" for r in new_rels)
        phi = round(conv / (conv + spec), 4) if conv + spec else None
        out.append({"date": t.isoformat(), "J": j, "Phi": phi, "active_systems": len(active), "updates": updates,
                    "observations": observed_days})
    return out


def render_convergence(root: Path, date: str, out_dir: Path) -> dict[str, Any]:
    root = Path(root)
    series = convergence_series(root, date)
    im, d = _card("Convergence watch: J(t)", f"PREREG-001 §6 · 14 days to {date}",
                  "J(t): mean pairwise overlap of watched systems' question footprints, rolling 7 days, reviewed changes only, "
                  "this station excluded. Gaps mean fewer than two systems changed: not computable, never zero. K(t) is not defined yet.")
    x0, y0, x1, y1 = 120, 190, W - 80, 560
    d.rectangle([x0, y0, x1, y1], outline=(60, 66, 76))
    for v in (0, 0.5, 1.0):
        yy = y1 - (y1 - y0) * v
        d.line([x0, yy, x1, yy], fill=(40, 46, 54))
        d.text((x0 - 50, yy - 10), f"{v:.1f}", font=_font(16), fill=DIM)
    n = len(series)
    step = (x1 - x0) / max(n - 1, 1)
    prev = None
    for i, p in enumerate(series):
        x = x0 + i * step
        if p["J"] is None:
            d.line([x, y1 - 6, x, y1], fill=COLORS["unknown"], width=2)
            prev = None
        else:
            y = y1 - (y1 - y0) * p["J"]
            if prev:
                d.line([prev, (x, y)], fill=ACCENT, width=4)
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=ACCENT)
            prev = (x, y)
        if i % 2 == 0 or i == n - 1:
            d.text((x - 22, y1 + 10), p["date"][5:], font=_font(14), fill=DIM)
        d.text((x - 6, y1 + 30), str(p["updates"]) if p["observations"] else "–", font=_font(13), fill=DIM)
    d.text((x0, y1 + 50), "small numbers: changed updates behind each point; – means no reviewed observation in the window",
           font=_font(13), fill=DIM)
    computable = [p for p in series if p["J"] is not None]
    last = series[-1]
    msg = (f"Today: J = {last['J']}" if last["J"] is not None else
           f"Today: not computable ({last['active_systems']} watched system(s) changed in the window)")
    d.text((x0, 150), msg + (f" · Φ = {last['Phi']}" if last["Phi"] is not None else " · Φ: no relationships yet"),
           font=_font(20, bold=True), fill=FG)
    inputs = [root / "chronology/events.jsonl", root / "chronology/relationships.jsonl", root / "broadcast/mapping/sources.json"]
    return _write("convergence", date, [(im, 25.0)], inputs, root, out_dir,
                  {"series": series, "computable_points": len(computable)})


RENDERERS = {"updates": render_updates, "board": render_board, "convergence": render_convergence}


# ------------------------------------------------------------------ program: template -> run sheet
def program(root: Path, template: dict[str, Any], date: str, out_dir: Path, observation_date: str | None = None) -> dict[str, Any]:
    """Render the template's observation segments, then fill the rest of the day from approved episodes.

    Template: {"title": "...", "observation_date": "YYYY-MM-DD", "render": ["updates", "board", "convergence"],
               "rotation": [sha256, ...], "fallback": sha256}
    Output: rendered MP4s + manifests, and a run sheet. Rendered segments are kind "new"; the fill's first
    pass of each episode is "approved", later passes "replay". Rendered assets still need Leo's approval.
    """
    from broadcast.runsheet import runsheet as rs
    root = Path(root)
    obs_date = observation_date or template.get("observation_date") or date
    cat = json.loads((root / rs.CATALOG).read_text())
    approved = {e["sha256"]: e for e in cat["approved"] if e.get("sha256")}
    mans = [RENDERERS[k](root, obs_date, out_dir) for k in template.get("render", [])]
    rotation = template["rotation"]
    for h in rotation:
        if h not in approved:
            raise ValueError(f"rotation asset {h[:8]}… is not approved for air")
    segs, t, seen = [], 0, set()
    for m in mans:
        segs.append({"start_s": t, "length_s": m["duration_s"], "kind": "new",
                     "asset": {"sha256": m["sha256"], "title": f"{m['kind']} {m['date']} (rendered)"}})
        t += m["duration_s"]
    i = 0
    while t < rs.DAY_S:
        h = rotation[i % len(rotation)]
        e = approved[h]
        length = min(e["duration_s"], rs.DAY_S - t)
        segs.append({"start_s": t, "length_s": length, "kind": "replay" if h in seen else "approved",
                     "asset": {"sha256": h, "title": e["title"]}})
        seen.add(h)
        t += length
        i += 1
    sheet = {"schema_version": "0.1", "sheet_id": f"RS-{date.replace('-', '')}-{template.get('id', 'A')}",
             "broadcast_date": date, "stream": {"title": template["title"]}, "day_length_s": rs.DAY_S,
             "fallback": {"sha256": template.get("fallback", rotation[0])}, "approval": None, "prep": None,
             "rendered": [{"kind": m["kind"], "sha256": m["sha256"], "manifest": f"{m['kind']}-{m['date']}.json"} for m in mans],
             "segments": segs}
    (out_dir / f"{sheet['sheet_id']}.json").write_text(json.dumps(sheet, indent=1, ensure_ascii=False) + "\n")
    return sheet


def propose(root: Path, manifests: list[dict[str, Any]]) -> int:
    """Add rendered segments to the catalog as awaiting_approval (never as approved)."""
    p = Path(root) / "broadcast/catalog/reuse-tier.json"
    cat = json.loads(p.read_text())
    have = {e.get("sha256") for e in cat.get("approved", []) + cat.get("awaiting_approval", [])}
    n = 0
    for m in manifests:
        if m["sha256"] in have:
            continue
        cat.setdefault("awaiting_approval", []).append({
            "title": f"Rendered {m['kind']} segment, {m['date']}", "tier": "observation", "duration_s": m["duration_s"],
            "sha256_prefix": m["sha256"][:8], "sha256": m["sha256"], "sha256_source": f"broadcast/render/out/{m['date']}/{m['file']} (manifest {m['kind']}-{m['date']}.json)",
            "made": f"{RENDERER_VERSION}, {m['renderer']}", "released": False})
        n += 1
    p.write_text(json.dumps(cat, indent=1, ensure_ascii=False) + "\n")
    return n
