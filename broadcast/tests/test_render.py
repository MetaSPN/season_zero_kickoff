"""PREREG-001 M4 tests: each renderer produces a segment from the sample run sheet (template)."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from broadcast.render.render import convergence_series, program, propose, render_board, render_updates
from broadcast.runsheet import runsheet as rs

REPO = Path(__file__).resolve().parents[2]
DATE = "2026-12-24"


def _reuse_only(root: Path) -> None:
    """Start from the reuse tier alone: rendered (observation) segments that Leo approved for a past day
    are live catalog state, and would make a fresh render of that day already approved. Test-only."""
    p = root / "broadcast/catalog/reuse-tier.json"
    c = json.loads(p.read_text())
    for k in ("approved", "awaiting_approval"):
        c[k] = [e for e in c.get(k, []) if e.get("tier") != "observation"]
    p.write_text(json.dumps(c, indent=2))


@pytest.fixture(scope="module")
def root(tmp_path_factory) -> Path:
    r = tmp_path_factory.mktemp("render")
    for rel in ("chronology", "open-questions", "broadcast/catalog"):
        shutil.copytree(REPO / rel, r / rel)
    for rel in ("broadcast/watch/watchlist.json", "broadcast/mapping/sources.json", "broadcast/render/templates/day-a.json"):
        (r / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, r / rel)
    _reuse_only(r)
    return r


def _duration(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def test_program_renders_every_segment_and_fills_the_day(root: Path, tmp_path: Path) -> None:
    tpl = json.loads((root / "broadcast/render/templates/day-a.json").read_text())
    sheet = program(root, tpl, "2026-12-25", tmp_path, observation_date=DATE)
    kinds = [r["kind"] for r in sheet["rendered"]]
    assert kinds == ["updates", "board", "convergence"]
    for r in sheet["rendered"]:
        man = json.loads((tmp_path / r["manifest"]).read_text())
        mp4 = tmp_path / man["file"]
        assert mp4.exists() and abs(_duration(mp4) - man["duration_s"]) < 1.0
        assert man["approval"] == "awaiting_approval"
    # Unapproved rendered segments are refused for air ...
    cat = rs.load_catalog(root)
    assert not rs.validate(sheet, cat)["valid"]
    # ... proposed, they are still refused (awaiting approval) ...
    mans = [json.loads((tmp_path / r["manifest"]).read_text()) for r in sheet["rendered"]]
    assert propose(root, mans) == 3 and propose(root, mans) == 0
    assert not rs.validate(sheet, rs.load_catalog(root))["valid"]
    # ... and once approved the same sheet covers 24 h and validates, with no code change.
    p = root / "broadcast/catalog/reuse-tier.json"
    c = json.loads(p.read_text())
    c["approved"] += c.pop("awaiting_approval")
    c["awaiting_approval"] = []
    p.write_text(json.dumps(c))
    res = rs.validate(sheet, rs.load_catalog(root))
    assert res["valid"], res["errors"]
    assert res["covered_s"] == rs.DAY_S and res["seconds_by_kind"]["new"] > 0


def test_renders_are_deterministic(root: Path, tmp_path: Path) -> None:
    a = render_board(root, DATE, tmp_path / "a")
    b = render_board(root, DATE, tmp_path / "b")
    assert a["sha256"] == b["sha256"]


def test_unreviewed_source_is_shown_unknown(root: Path, tmp_path: Path) -> None:
    m = render_updates(root, "2026-12-01", tmp_path)  # no reviewed watch events that day
    assert {r["outcome"] for r in m["facts"]["rows"]} == {"unknown"}


def test_convergence_gap_is_never_zero(root: Path) -> None:
    s = convergence_series(root, DATE)
    assert len(s) == 14
    assert all(p["J"] is None for p in s if p["active_systems"] < 2)
