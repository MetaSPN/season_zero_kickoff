"""One-command prep the day before (PREREG-001 M6), with Leo's start and stop times recorded (A3).

  python3 -m broadcast.prep start   --date 2026-12-29 --observation-date 2026-12-28 [--at ISO]
  python3 -m broadcast.prep approve --date 2026-12-29 --by "Leo Guinan" [--at ISO]
  python3 -m broadcast.prep status  --date 2026-12-29

start   records the start time, renders the observation block (M4), fills the day from approved episodes,
        proposes the rendered segments for approval, validates the sheet and writes REVIEW.md with a still
        of each rendered segment. Nothing is approved by this step.
approve records Leo's approval and the stop time: the rendered segments named in the sheet move to the
        approved catalog with his name and time, the sheet gets approval and prep, and it must validate with
        approval required. The prep minutes are written to prep.json; A3 asks for under 60.

--at lets the operator record the time of Leo's own message when an agent runs the command on his word.
The times are Leo's, never the agent's working time. Each step appends to prep.json's history; nothing is
overwritten.
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from broadcast.render.render import program, propose
from broadcast.runsheet import runsheet as rs

ET = ZoneInfo("America/New_York")
A3_LIMIT_MIN = 60
DEFAULT_TEMPLATE = Path("broadcast/render/templates/day-a.json")


def _now() -> str:
    return dt.datetime.now(ET).replace(microsecond=0).isoformat()


def _iso(v: str) -> dt.datetime:
    d = dt.datetime.fromisoformat(v)
    if d.tzinfo is None:
        raise ValueError(f"time needs a zone: {v}")
    return d


def prep_dir(root: Path, date: str) -> Path:
    return Path(root) / "broadcast" / "prep" / date


def _load(root: Path, date: str) -> dict[str, Any]:
    p = prep_dir(root, date) / "prep.json"
    return json.loads(p.read_text()) if p.exists() else {}


def _save(root: Path, date: str, rec: dict[str, Any]) -> None:
    p = prep_dir(root, date) / "prep.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")


def start(root: Path, date: str, observation_date: str | None = None, at: str | None = None,
          template_path: Path | None = None) -> dict[str, Any]:
    root = Path(root)
    rec = _load(root, date)
    if rec.get("approved_at"):
        raise RuntimeError(f"prep for {date} is already approved; start a new date")
    started = at or _now()
    _iso(started)
    out = prep_dir(root, date)
    tpl = json.loads((root / (template_path or DEFAULT_TEMPLATE)).read_text())
    obs = observation_date or (dt.date.fromisoformat(date) - dt.timedelta(days=1)).isoformat()
    sheet = program(root, tpl, date, out, observation_date=obs)
    mans = [json.loads((out / r["manifest"]).read_text()) for r in sheet["rendered"]]
    proposed = propose(root, mans)
    stills = []
    for m in mans:
        png = out / f"{m['kind']}-{m['date']}.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", str(out / m["file"]), "-frames:v", "1", str(png)], check=True)
        stills.append(png.name)
    res = rs.validate(sheet, rs.load_catalog(root))
    review = [f"# Prep for {date} (observations of {obs})", "",
              f"Started {started}. To approve: `python3 -m broadcast.prep approve --date {date} --by \"Leo Guinan\"`.", "",
              "## Rendered segments (new programming, awaiting your approval)", ""]
    for m, png in zip(mans, stills):
        review.append(f"- **{m['kind']}** · {m['duration_s']} s · sha256 `{m['sha256'][:12]}…` · still: `{png}`")
        if m["kind"] == "updates":
            for r in m["facts"]["rows"]:
                review.append(f"  - {r['label']}: {r['outcome']}")
        if m["kind"] == "convergence":
            last = m["facts"]["series"][-1]
            review.append(f"  - J today: {last['J'] if last['J'] is not None else 'not computable'}")
    review += ["", "## The rest of the day", "",
               f"{res['seconds_by_kind']['approved']} s approved (first passes), {res['seconds_by_kind']['replay']} s deliberate replay, "
               f"{len(sheet['segments'])} segments, sheet `{sheet['sheet_id']}`.", "",
               "## Validator before approval", "", "Errors (expected until you approve the rendered segments):"]
    review += [f"- {e}" for e in res["errors"]] or ["- none"]
    (out / "REVIEW.md").write_text("\n".join(review) + "\n")
    rec.setdefault("history", []).append({"step": "start", "at": started, "sheet_id": sheet["sheet_id"],
                                          "sheet_sha256": rs.canonical_digest(sheet), "proposed": proposed})
    rec.update({"broadcast_date": date, "observation_date": obs, "sheet": f"{sheet['sheet_id']}.json",
                "started_at": started, "approved_at": None, "by": None, "minutes": None, "a3_under_60": None})
    _save(root, date, rec)
    return {"sheet": sheet, "validation": res, "review": str(out / "REVIEW.md"), "prep": rec}


def approve(root: Path, date: str, by: str, at: str | None = None) -> dict[str, Any]:
    root = Path(root)
    rec = _load(root, date)
    if not rec.get("started_at"):
        raise RuntimeError(f"no prep started for {date}")
    if not by.strip():
        raise ValueError("approval needs a name")
    stopped = at or _now()
    if _iso(stopped) < _iso(rec["started_at"]):
        raise ValueError("stop time is before the start time")
    out = prep_dir(root, date)
    sheet_path = out / rec["sheet"]
    sheet = json.loads(sheet_path.read_text())
    cat_path = root / rs.CATALOG
    cat = json.loads(cat_path.read_text())
    want = {r["sha256"] for r in sheet.get("rendered", [])}
    keep = []
    for e in cat.get("awaiting_approval", []):
        if e.get("sha256") in want:
            e["approved_by"] = f"{by}, {stopped} (prep for {date})"
            cat["approved"].append(e)
        else:
            keep.append(e)
    cat["awaiting_approval"] = keep
    cat["approved_total_s"] = sum(e.get("duration_s", 0) for e in cat["approved"])
    cat_path.write_text(json.dumps(cat, indent=1, ensure_ascii=False) + "\n")
    sheet["approval"] = {"by": by, "at": stopped}
    sheet["prep"] = {"started_at": rec["started_at"], "stopped_at": stopped}
    res = rs.validate(sheet, rs.load_catalog(root), require_approval=True)
    if not res["valid"]:
        raise RuntimeError("sheet does not validate with approval: " + "; ".join(res["errors"][:5]))
    sheet_path.write_text(json.dumps(sheet, indent=1, ensure_ascii=False) + "\n")
    minutes = res["prep_minutes"]
    rec["history"].append({"step": "approve", "at": stopped, "by": by, "sheet_sha256": rs.canonical_digest(sheet),
                           "minutes": minutes})
    rec.update({"approved_at": stopped, "by": by, "minutes": minutes, "a3_under_60": minutes < A3_LIMIT_MIN})
    _save(root, date, rec)
    return {"prep": rec, "validation": res}
