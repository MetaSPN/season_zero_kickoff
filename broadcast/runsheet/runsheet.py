"""Run sheets (PREREG-001 M3): one JSON file defines a broadcast day, and a validator checks it.

  python3 -m broadcast.runsheet validate <sheet.json> [--require-approval]
  python3 -m broadcast.runsheet fill --date 2026-12-29 --title "..." --rotation <sha256> [<sha256> ...] --out <sheet.json>
  python3 -m broadcast.runsheet digest <sheet.json>

A sheet is valid only if:
- it covers exactly 86,400 s, starting at 0, with no gap and no overlap;
- every segment names an asset by its full sha256, and that digest is approved for air in
  broadcast/catalog/reuse-tier.json (a prefix is not enough; "awaiting approval" is refused);
- every segment has exactly one kind: approved | replay | new | fallback;
  - the first pass of an asset in the sheet is never "replay"; every later pass of it must be "replay";
  - "new" (newly produced programming) is refused for an asset the catalog records as already released;
  - "fallback" segments must use the sheet's declared fallback asset;
- no segment runs past the end of its asset (in_s + length_s <= the catalog's duration_s).

The validator does not check that the files exist or that their bytes hash to these digests. That is the
playout's job on the host (M5), before anything is sent.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import re
from pathlib import Path

DAY_S = 86_400
KINDS = ("approved", "replay", "new", "fallback")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CATALOG = Path("broadcast/catalog/reuse-tier.json")


def canonical_digest(sheet: dict) -> str:
    """sha256 of the sheet's canonical JSON (sorted keys, compact). Playout logs carry this digest."""
    blob = json.dumps(sheet, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(blob).hexdigest()


def load_catalog(root: Path) -> dict:
    cat = json.loads((root / CATALOG).read_text())
    approved = {e["sha256"]: e for e in cat.get("approved", []) if HEX64.match(e.get("sha256") or "")}
    pending = {e["sha256"] for e in cat.get("awaiting_approval", []) if HEX64.match(e.get("sha256") or "")}
    prefix_only = [e["title"] for e in cat.get("approved", []) if not HEX64.match(e.get("sha256") or "")]
    return {"approved": approved, "pending": pending, "prefix_only": prefix_only}


def _iso(v) -> _dt.datetime | None:
    try:
        d = _dt.datetime.fromisoformat(v)
        return d if d.tzinfo else None
    except (TypeError, ValueError):
        return None


def validate(sheet: dict, catalog: dict, require_approval: bool = False) -> dict:
    errors: list[str] = []
    warn: list[str] = []
    if sheet.get("schema_version") != "0.1":
        errors.append("schema_version must be '0.1'")
    if not DATE.match(str(sheet.get("broadcast_date", ""))):
        errors.append("broadcast_date must be YYYY-MM-DD")
    if not str((sheet.get("stream") or {}).get("title", "")).strip():
        errors.append("stream.title is required (each programme is its own stream)")
    if sheet.get("day_length_s") != DAY_S:
        errors.append(f"day_length_s must be {DAY_S}, got {sheet.get('day_length_s')!r}")

    approved = catalog["approved"]
    fb = (sheet.get("fallback") or {}).get("sha256") or ""
    if not HEX64.match(fb):
        errors.append("fallback.sha256 must be a full 64-hex digest")
    elif fb not in approved:
        errors.append("fallback asset is not approved for air")

    appr = sheet.get("approval")
    if appr is None:
        (errors if require_approval else warn).append("not approved: approval is null (nothing airs without Leo's approval)")
    elif not (str(appr.get("by", "")).strip() and _iso(appr.get("at"))):
        errors.append("approval needs 'by' and an ISO 'at' with a time zone")

    prep = sheet.get("prep")
    prep_min = None
    if prep is not None:
        a, b = _iso(prep.get("started_at")), _iso(prep.get("stopped_at"))
        if not (a and b) or b < a:
            errors.append("prep needs started_at <= stopped_at, ISO with time zone")
        else:
            prep_min = round((b - a).total_seconds() / 60, 1)

    segs = sheet.get("segments")
    if not isinstance(segs, list) or not segs:
        errors.append("segments must be a non-empty list")
        segs = []
    cursor = 0
    seen: set[str] = set()
    by_kind = {k: 0 for k in KINDS}
    for i, s in enumerate(segs):
        tag = f"segment {i}"
        start, length, in_s = s.get("start_s"), s.get("length_s"), s.get("in_s", 0)
        if not all(isinstance(x, int) and not isinstance(x, bool) for x in (start, length, in_s)):
            errors.append(f"{tag}: start_s, length_s and in_s must be integers (seconds)")
            continue
        if length <= 0 or in_s < 0:
            errors.append(f"{tag}: length_s must be > 0 and in_s >= 0")
        if start > cursor:
            errors.append(f"{tag}: gap of {start - cursor} s before it (at {cursor} s)")
        elif start < cursor:
            errors.append(f"{tag}: overlaps the previous segment by {cursor - start} s")
        cursor = start + length
        kind = s.get("kind")
        if kind not in KINDS:
            errors.append(f"{tag}: kind must be exactly one of {KINDS}, got {kind!r}")
        digest = (s.get("asset") or {}).get("sha256") or ""
        if not HEX64.match(digest):
            errors.append(f"{tag}: asset.sha256 must be a full 64-hex digest (a prefix is refused)")
            continue
        entry = approved.get(digest)
        if entry is None:
            why = "awaiting approval" if digest in catalog["pending"] else "not in the approved catalog"
            errors.append(f"{tag}: asset {digest[:12]}… is {why}")
            continue
        if in_s + length > int(entry["duration_s"]):
            errors.append(f"{tag}: runs past the end of '{entry['title']}' ({in_s}+{length} > {entry['duration_s']} s)")
        if kind == "fallback":
            if digest != fb:
                errors.append(f"{tag}: a fallback segment must use the declared fallback asset")
        elif digest in seen and kind != "replay":
            errors.append(f"{tag}: '{entry['title']}' already aired in this sheet, so this pass must be 'replay'")
        elif digest not in seen and kind == "replay":
            errors.append(f"{tag}: first pass of '{entry['title']}' in this sheet cannot be 'replay'")
        if kind == "new" and entry.get("released_et"):
            errors.append(f"{tag}: '{entry['title']}' was released {entry['released_et']}, so it is not 'new'")
        if kind != "fallback":
            seen.add(digest)
        if kind in by_kind:
            by_kind[kind] += length
    if segs and cursor != DAY_S:
        errors.append(f"sheet ends at {cursor} s, not {DAY_S} s" + (" (short)" if cursor < DAY_S else " (long)"))
    return {
        "valid": not errors,
        "errors": errors,
        "warnings": warn,
        "covered_s": cursor if segs else 0,
        "seconds_by_kind": by_kind,
        "segments": len(segs),
        "distinct_assets": len(seen),
        "prep_minutes": prep_min,
        "sheet_sha256": canonical_digest(sheet),
    }


def fill(date: str, title: str, rotation: list[str], catalog: dict, fallback: str | None = None,
         sheet_id: str | None = None) -> dict:
    """Build a 24-hour sheet by looping a rotation of approved assets. The first pass of each asset is
    'approved', every later pass 'replay'. The last segment is cut short to end at exactly 86,400 s."""
    approved = catalog["approved"]
    for d in rotation:
        if d not in approved:
            raise ValueError(f"{d[:12]}… is not approved for air")
    segs, t, seen = [], 0, set()
    while t < DAY_S:
        for d in rotation:
            if t >= DAY_S:
                break
            e = approved[d]
            length = min(int(e["duration_s"]), DAY_S - t)
            segs.append({"start_s": t, "length_s": length, "kind": "replay" if d in seen else "approved",
                         "asset": {"sha256": d, "title": e["title"]}})
            seen.add(d)
            t += length
    return {
        "schema_version": "0.1",
        "sheet_id": sheet_id or f"RS-{date}",
        "broadcast_date": date,
        "stream": {"title": title},
        "day_length_s": DAY_S,
        "fallback": {"sha256": fallback or rotation[0]},
        "approval": None,
        "prep": None,
        "segments": segs,
    }
