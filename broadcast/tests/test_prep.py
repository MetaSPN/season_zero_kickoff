"""PREREG-001 M6 tests: one-command prep with recorded start and stop times."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from broadcast.prep.prep import approve, start
from broadcast.runsheet import runsheet as rs

REPO = Path(__file__).resolve().parents[2]


def _reuse_only(root: Path) -> None:
    """Start from the reuse tier alone: rendered (observation) segments that Leo approved for a past day
    are live catalog state, and would make a fresh render of that day already approved. Test-only."""
    p = root / "broadcast/catalog/reuse-tier.json"
    c = json.loads(p.read_text())
    for k in ("approved", "awaiting_approval"):
        c[k] = [e for e in c.get(k, []) if e.get("tier") != "observation"]
    p.write_text(json.dumps(c, indent=2))


@pytest.fixture()
def root(tmp_path: Path) -> Path:
    for rel in ("chronology", "open-questions", "broadcast/catalog"):
        shutil.copytree(REPO / rel, tmp_path / rel)
    for rel in ("broadcast/watch/watchlist.json", "broadcast/mapping/sources.json", "broadcast/render/templates/day-a.json"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, tmp_path / rel)
    _reuse_only(tmp_path)
    return tmp_path


def test_timed_prep_start_to_approval(root: Path) -> None:
    r = start(root, "2026-12-25", "2026-12-24", at="2026-12-24T18:00:00-05:00")
    assert r["validation"]["errors"]  # rendered segments are not approved yet
    assert (root / "broadcast/prep/2026-12-25/REVIEW.md").exists()
    a = approve(root, "2026-12-25", "Leo Guinan", at="2026-12-24T18:22:30-05:00")
    assert a["validation"]["valid"]
    assert a["prep"]["minutes"] == 22.5 and a["prep"]["a3_under_60"] is True
    sheet = json.loads((root / "broadcast/prep/2026-12-25" / a["prep"]["sheet"]).read_text())
    assert rs.validate(sheet, rs.load_catalog(root), require_approval=True)["valid"]
    assert [h["step"] for h in a["prep"]["history"]] == ["start", "approve"]


def test_approval_before_start_is_refused(root: Path) -> None:
    start(root, "2026-12-25", "2026-12-24", at="2026-12-24T18:00:00-05:00")
    with pytest.raises(ValueError):
        approve(root, "2026-12-25", "Leo Guinan", at="2026-12-24T17:00:00-05:00")


def test_over_60_minutes_is_recorded_not_hidden(root: Path) -> None:
    start(root, "2026-12-25", "2026-12-24", at="2026-12-24T18:00:00-05:00")
    a = approve(root, "2026-12-25", "Leo Guinan", at="2026-12-24T19:30:00-05:00")
    assert a["prep"]["minutes"] == 90.0 and a["prep"]["a3_under_60"] is False
