"""PREREG-001 M2 tests: one day's deltas mapped and validated; nothing enters the ledger unreviewed."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from broadcast.mapping.mapper import ReviewError, map_day, promote, review, status, validate_candidates
from broadcast.newsroom.validate import validate_repository

REPO = Path(__file__).resolve().parents[2]
DATE = "2026-12-23"


@pytest.fixture()
def root(tmp_path: Path) -> Path:
    for rel in ("broadcast/schemas", "open-questions", "chronology", f"broadcast/watch/observations/{DATE}"):
        shutil.copytree(REPO / rel, tmp_path / rel)
    for rel in (f"broadcast/watch/daily/{DATE}.json", "broadcast/watch/watchlist.json", "broadcast/mapping/sources.json"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, tmp_path / rel)
    # Start from the ledger as it was before any watch candidate was reviewed.
    for name, prefix, key in (("events.jsonl", "evt-watch-2", "event_id"), ("claims.jsonl", "clm-watch-", "claim_id")):
        p = tmp_path / "chronology" / name
        keep = [l for l in p.read_text().splitlines() if l.strip() and not json.loads(l)[key].startswith(prefix)]
        p.write_text("\n".join(keep) + "\n")
    return tmp_path


def _events(root: Path) -> list[str]:
    return [json.loads(l)["event_id"] for l in (root / "chronology/events.jsonl").read_text().splitlines() if l.strip()]


def test_one_day_mapped_and_validated(root: Path) -> None:
    doc = map_day(root, DATE)
    assert {c["source_id"] for c in doc["candidates"]} == {
        "emad-dot-product", "pequalnp-proofs", "season-zero-kickoff", "openai-math", "three-constants"}
    assert doc["counts"] == {"changed": 1, "unchanged": 4, "unknown": 0}
    assert validate_candidates(root, DATE) == []
    self_c = next(c for c in doc["candidates"] if c["source_id"] == "season-zero-kickoff")
    assert self_c["self_observation"] and self_c["proposed_event"]["question_ids"] == []


def test_mapping_is_deterministic(root: Path) -> None:
    a = (map_day(root, DATE), (root / f"broadcast/mapping/queue/{DATE}/candidates.json").read_bytes())
    b = (map_day(root, DATE), (root / f"broadcast/mapping/queue/{DATE}/candidates.json").read_bytes())
    assert a[1] == b[1]


def test_nothing_enters_unreviewed(root: Path) -> None:
    before = _events(root)
    map_day(root, DATE)
    assert promote(root, DATE) == []
    assert _events(root) == before
    assert all(s["review"] == "pending" for s in status(root, DATE))


def test_reviewed_accept_promotes_once_and_ledger_validates(root: Path) -> None:
    map_day(root, DATE)
    cid = f"cand-{DATE.replace('-', '')}-emad-dot-product"
    review(root, DATE, cid, "accept", "Leo", at="2026-12-24T21:00:00Z")
    review(root, DATE, f"cand-{DATE.replace('-', '')}-openai-math", "reject", "Leo", at="2026-12-24T21:00:00Z")
    written = promote(root, DATE)
    assert written == [f"evt-watch-{DATE.replace('-', '')}-emad-dot-product"]
    assert promote(root, DATE) == []  # idempotent
    rep = validate_repository(root)
    assert not [e for e in rep["errors"] if "evt-watch" in e or "clm-watch" in e], rep["errors"]


def test_review_requires_named_reviewer_and_known_candidate(root: Path) -> None:
    map_day(root, DATE)
    with pytest.raises(ReviewError):
        review(root, DATE, f"cand-{DATE.replace('-', '')}-emad-dot-product", "accept", "  ")
    with pytest.raises(ReviewError):
        review(root, DATE, "cand-nope", "accept", "Leo")


def test_review_against_older_mapping_does_not_promote(root: Path) -> None:
    map_day(root, DATE)
    review(root, DATE, f"cand-{DATE.replace('-', '')}-emad-dot-product", "accept", "Leo", at="2026-12-24T21:00:00Z")
    cfg = json.loads((root / "broadcast/mapping/sources.json").read_text())
    cfg["sources"]["emad-dot-product"]["question_ids"] = ["Q-003"]
    (root / "broadcast/mapping/sources.json").write_text(json.dumps(cfg))
    map_day(root, DATE)  # remapped: the earlier accept no longer matches
    assert promote(root, DATE) == []


def test_unavailable_source_is_unknown_not_unchanged(root: Path) -> None:
    p = root / f"broadcast/watch/daily/{DATE}.json"
    daily = json.loads(p.read_text())
    daily["sources"] = [s for s in daily["sources"] if s["source_id"] != "openai-math"]
    p.write_text(json.dumps(daily))
    doc = map_day(root, DATE)
    c = next(c for c in doc["candidates"] if c["source_id"] == "openai-math")
    assert c["outcome"] == "unknown"
    assert c["proposed_event"]["verification_status"] == "dormant_observation_unavailable"
    assert validate_candidates(root, DATE) == []


def test_changed_commits_are_described_from_observation(root: Path) -> None:
    run_dir = next((root / f"broadcast/watch/observations/{DATE}").iterdir())
    p = run_dir / "three-constants.json"
    obs = json.loads(p.read_text())
    obs.update(status="new_developments", research_change=True,
               head={"before": "a" * 40, "after": "b" * 40},
               new_commits=[{"sha": "b" * 40, "committed_at": "2026-12-23T18:00:00Z",
                             "subject": "Add proof sketch", "class": "research"}])
    p.write_text(json.dumps(obs))
    d = root / f"broadcast/watch/daily/{DATE}.json"
    daily = json.loads(d.read_text())
    for s in daily["sources"]:
        if s["source_id"] == "three-constants":
            s["status"] = s["runs"][0]["status"] = "new_developments"
    d.write_text(json.dumps(daily))
    doc = map_day(root, DATE)
    c = next(c for c in doc["candidates"] if c["source_id"] == "three-constants")
    ev = c["proposed_event"]
    assert c["outcome"] == "changed" and ev["claim_type"] == "source_reported"
    assert '"Add proof sketch"' in ev["summary"] and ev["occurred_at"] == "2026-12-23T18:00:00Z"
    assert validate_candidates(root, DATE) == []
