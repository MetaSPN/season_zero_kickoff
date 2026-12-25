"""PREREG-001 M2: watcher deltas -> candidate ledger events in a review queue.

Nothing enters the ledger unreviewed:

* ``map_day`` reads one watch date's daily view and its per-run observations and
  writes ``queue/<date>/candidates.json``: one candidate per watched source, each
  with a proposed ledger event (and the source's claim, if the ledger lacks it).
  Mapping is deterministic: the same inputs give the same bytes.
* ``review`` appends a reviewer's decision (accept / reject) to the append-only
  ``queue/<date>/reviews.jsonl``. The reviewer must be named.
* ``promote`` appends to ``chronology/`` only candidates whose latest decision is
  ``accept`` and that are not already in the ledger. Anything else stays queued.

Statuses map as follows (M4 rule: unknown is never shown as unchanged):

* ``new_developments`` / ``baseline`` -> ``changed``: event type ``claim_recorded``,
  claim type ``source_reported`` (the content is the source's, not checked here).
* ``verified_no_change`` -> ``unchanged``: claim type ``empirically_observed``; a
  successful observation that nothing moved.
* ``observation_unavailable`` (or a source absent from the day) -> ``unknown``:
  claim type ``unresolved``, verification ``dormant_observation_unavailable``.

The station's own repository is mapped as self-observation with no question links.
"""
from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from broadcast.newsroom.validate import load_jsonl, sha256_canonical_json, sha256_file, validate_event

MAPPER_VERSION = "m2-0.1"
LICENSE = "CC-BY-4.0-proposed"
SUBJECT_MAX = 120
SUBJECTS_SHOWN = 3

OUTCOME = {
    "new_developments": "changed",
    "baseline": "changed",
    "verified_no_change": "unchanged",
    "observation_unavailable": "unknown",
}


class ReviewError(ValueError):
    pass


# ---------------------------------------------------------------- paths / io
def _mapping_dir(root: Path) -> Path:
    return root / "broadcast" / "mapping"


def queue_dir(root: Path, date: str) -> Path:
    return _mapping_dir(root) / "queue" / date


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def _rel(root: Path, p: Path) -> str:
    return p.resolve().relative_to(root.resolve()).as_posix()


def load_config(root: Path) -> dict[str, Any]:
    return json.loads((_mapping_dir(root) / "sources.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- mapping
def _short(sha: str | None) -> str:
    return (sha or "")[:7] or "none"


def _clean(text: str) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= SUBJECT_MAX else text[: SUBJECT_MAX - 1] + "…"


def _describe_change(obs: dict[str, Any]) -> tuple[str, list[str]]:
    """Plain description of a delta, built only from fields the watcher observed."""
    parts: list[str] = []
    notes: list[str] = []
    if obs.get("status") == "baseline":
        parts.append("first observation (baseline); no earlier state to compare")
    head = obs.get("head") or {}
    commits = obs.get("new_commits") or []
    if commits:
        classes: dict[str, int] = {}
        for c in commits:
            classes[c.get("class", "uncertain")] = classes.get(c.get("class", "uncertain"), 0) + 1
        cls = ", ".join(f"{n} {k}" for k, n in sorted(classes.items()))
        parts.append(f"default branch {_short(head.get('before'))} -> {_short(head.get('after'))}, {len(commits)} new commit(s) ({cls})")
        subj = [f'"{_clean(c.get("subject", ""))}"' for c in commits[:SUBJECTS_SHOWN]]
        parts.append("subjects as written by the source: " + "; ".join(subj) + (" …" if len(commits) > SUBJECTS_SHOWN else ""))
    if obs.get("history_rewritten"):
        parts.append("default-branch history was rewritten")
        notes.append("history rewrite: earlier commits may no longer be reachable")
    if obs.get("default_branch_changed"):
        parts.append(f"default branch is now {obs.get('default_branch')}")
    for x in obs.get("refs_moved") or []:
        cc = x.get("class_counts") or {}
        cls = ", ".join(f"{n} {k}" for k, n in sorted(cc.items()) if n)
        ff = "fast-forward" if x.get("fast_forward") else "not fast-forward"
        parts.append(f"{x['ref'].replace('refs/heads/', '').replace('refs/tags/', 'tag ')} moved {_short(x.get('before'))} -> {_short(x.get('after'))} ({ff}; {x.get('commits_classified', 0)} commit(s): {cls or 'none classified'})")
    for x in obs.get("refs_added") or []:
        parts.append(f"{x['ref'].replace('refs/heads/', '').replace('refs/tags/', 'tag ')} added at {_short(x.get('sha'))}")
    for x in obs.get("refs_removed") or []:
        parts.append(f"{x['ref'].replace('refs/heads/', '').replace('refs/tags/', 'tag ')} removed (was {_short(x.get('sha'))})")
    if obs.get("classification_uncertain") or obs.get("new_commits_truncated"):
        notes.append("commit range truncated or uncertain; counted as research")
    return "; ".join(parts) or "change reported with no ref detail", notes


def _latest_commit_time(obs: dict[str, Any]) -> str | None:
    times = [c.get("committed_at") for c in (obs.get("new_commits") or []) if c.get("committed_at")]
    return max(times) if times else None


def _pick_run(root: Path, date: str, entry: dict[str, Any]) -> tuple[dict[str, Any] | None, Path | None]:
    """The run whose status equals the day's status (the most informative one); latest such run."""
    want = entry.get("status")
    chosen = None
    for r in entry.get("runs", []):
        if r.get("status") == want:
            chosen = r
    if chosen is None:
        return None, None
    p = root / "broadcast" / "watch" / "observations" / date / chosen["run_id"] / f"{entry['source_id']}.json"
    if not p.exists():
        return None, None
    return json.loads(p.read_text(encoding="utf-8")), p


def _proposed_claim(sid: str, label: str, cfg: dict[str, Any]) -> dict[str, Any]:
    self_obs = bool(cfg.get("self_observation"))
    return {
        "schema_version": "0.1",
        "claim_id": cfg["claim_id"],
        "study_id": "PREREG-001",
        "claim_type": "empirically_observed",
        "verification_status": "unreviewed",
        "summary": (f"Watched source '{sid}' ({label}): daily repository observations by the PREREG-001 watcher. "
                    + ("This is the station's own repository: self-observation, never counted as convergence." if self_obs
                       else "Each event records what changed, that nothing changed, or that the day is unknown.")),
        "scope": "Git refs and default-branch commits only; see the observation boundary in each observation file",
        "assumptions": ["A commit or ref change is activity, not a verified result",
                        "Question links are the mapper's proposal, reviewed by a human"],
        "baseline_comparator": "The previous successful observation of the same source",
        "question_ids": list(cfg.get("question_ids", [])),
        "visibility": "public",
    }


def map_day(root: Path, date: str, now: str | None = None) -> dict[str, Any]:
    root = Path(root)
    daily_path = root / "broadcast" / "watch" / "daily" / f"{date}.json"
    if not daily_path.exists():
        raise FileNotFoundError(f"no daily view for {date}: {daily_path}")
    daily = json.loads(daily_path.read_text(encoding="utf-8"))
    config = load_config(root)
    watchlist = json.loads((root / "broadcast" / "watch" / "watchlist.json").read_text(encoding="utf-8"))
    ledger_claims = {c.get("claim_id") for c in load_jsonl(root / "chronology" / "claims.jsonl")}
    by_source = {s["source_id"]: s for s in daily.get("sources", [])}

    candidates: list[dict[str, Any]] = []
    unmapped: list[dict[str, Any]] = []
    for src in watchlist.get("sources", []):
        sid, label = src["source_id"], src.get("label", src["source_id"])
        cfg = config["sources"].get(sid)
        if cfg is None:
            unmapped.append({"source_id": sid, "reason": "no mapping entry in broadcast/mapping/sources.json"})
            continue
        entry = by_source.get(sid)
        obs, obs_path = (None, None) if entry is None else _pick_run(root, date, entry)
        status = entry.get("status") if entry else "observation_unavailable"
        outcome = OUTCOME.get(status, "unknown")
        if obs is None and outcome != "unknown":
            outcome, status = "unknown", "observation_unavailable"
        notes: list[str] = []
        evidence = [{"locator": _rel(root, daily_path), "sha256": sha256_file(daily_path), "license": LICENSE}]
        if obs_path is not None:
            evidence.insert(0, {"locator": _rel(root, obs_path), "sha256": sha256_file(obs_path), "license": LICENSE})
        observed_at = (obs or {}).get("observed_at_utc")
        run_id = (obs or {}).get("run_id")
        if outcome == "changed":
            desc, notes = _describe_change(obs)
            summary = f"{label}: changed on {date} (watcher run {run_id}). {desc}."
            claim_type, verification = "source_reported", "unreviewed"
        elif outcome == "unchanged":
            summary = (f"{label}: verified no change on {date} (watcher run {run_id}); refs and default branch match "
                       f"the previous successful observation ({obs.get('previous_observed_at_utc')}).")
            claim_type, verification = "empirically_observed", "unreviewed"
        else:
            stage = (obs or {}).get("failed_stage") or ("absent from the daily view" if entry is None else "no observation file")
            summary = (f"{label}: unknown on {date}. The watcher could not observe it ({stage}). "
                       "Unknown is not unchanged and does not satisfy the repository-update obligation.")
            claim_type, verification = "unresolved", "dormant_observation_unavailable"
        if cfg.get("self_observation"):
            notes.append("self-observation: the station's own repository; no question links, never counted as convergence")
        if outcome == "changed" and not cfg.get("question_ids") and not cfg.get("self_observation"):
            notes.append("changed but no question link: reported as unmapped")
            unmapped.append({"source_id": sid, "reason": "changed with no question link"})
        event = {
            "schema_version": "0.1",
            "event_id": f"evt-watch-{date.replace('-', '')}-{sid}",
            "event_type": "claim_recorded",
            "claim_id": cfg["claim_id"],
            "actor_ids": list(cfg.get("actor_ids", [])),
            "question_ids": list(cfg.get("question_ids", [])),
            "occurred_at": _latest_commit_time(obs) if obs else None,
            "first_documented_at": observed_at,
            "public_disclosed_at": None,
            "recorded_at": observed_at or f"{date}T23:59:59Z",
            "time_precision": "day",
            "claim_type": claim_type,
            "verification_status": verification,
            "summary": summary,
            "assumptions": ["Observed through git only: no pull requests, issues, CI or file contents",
                            "Commit subjects are the source's own words, quoted, not checked"],
            "evidence": evidence,
            "resource_receipt": None,
            "supersedes": [],
            "visibility": "public",
        }
        cand = {
            "candidate_id": f"cand-{date.replace('-', '')}-{sid}",
            "source_id": sid,
            "watch_date": date,
            "outcome": outcome,
            "watch_status": status,
            "self_observation": bool(cfg.get("self_observation")),
            "proposed_event": event,
            "proposed_claim": None if cfg["claim_id"] in ledger_claims else _proposed_claim(sid, label, cfg),
            "mapper_notes": notes,
            "mapping_rationale": cfg.get("rationale", ""),
        }
        candidates.append(cand)

    doc = {
        "schema_version": "0.1",
        "mapper_version": MAPPER_VERSION,
        "watch_date": date,
        "daily_view": {"locator": _rel(root, daily_path), "sha256": sha256_file(daily_path)},
        "mapping_config_sha256": sha256_file(_mapping_dir(root) / "sources.json"),
        "rule": "candidates only; nothing enters chronology/ without a named reviewer's accept in reviews.jsonl",
        "counts": {k: sum(1 for c in candidates if c["outcome"] == k) for k in ("changed", "unchanged", "unknown")},
        "candidates": candidates,
        "unmapped": unmapped,
    }
    doc["payload_sha256"] = sha256_canonical_json(doc)
    out = queue_dir(root, date) / "candidates.json"
    _atomic_write(out, json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    return doc


# ---------------------------------------------------------------- validation
def validate_candidates(root: Path, date: str) -> list[str]:
    root = Path(root)
    path = queue_dir(root, date) / "candidates.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    errors: list[str] = []
    body = {k: v for k, v in doc.items() if k != "payload_sha256"}
    if sha256_canonical_json(body) != doc.get("payload_sha256"):
        errors.append("candidates.json: payload_sha256 mismatch")
    try:
        import jsonschema  # optional; the deterministic checks below run either way
        schemas = root / "broadcast" / "schemas"
        store = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in schemas.glob("*.schema.json")}
        from referencing import Registry, Resource
        reg = Registry().with_resources([(k, Resource.from_contents(v)) for k, v in store.items()])
        ev_v = jsonschema.Draft202012Validator(store["event.schema.json"], registry=reg)
        cl_v = jsonschema.Draft202012Validator(store["claim.schema.json"], registry=reg)
    except Exception:  # pragma: no cover - environment without jsonschema/referencing
        ev_v = cl_v = None
    qids = {q["question_id"] for q in json.loads((root / "open-questions" / "index.json").read_text())["questions"]}
    seen: set[str] = set()
    for c in doc["candidates"]:
        ev = c["proposed_event"]
        if c["candidate_id"] in seen:
            errors.append(f"duplicate candidate {c['candidate_id']}")
        seen.add(c["candidate_id"])
        errors.extend(validate_event(ev, root=root, public_only=True))
        if ev_v is not None:
            errors.extend(f"{ev['event_id']}: {e.message}" for e in ev_v.iter_errors(ev))
        if c.get("proposed_claim") and cl_v is not None:
            errors.extend(f"{c['proposed_claim']['claim_id']}: {e.message}" for e in cl_v.iter_errors(c["proposed_claim"]))
        for q in ev["question_ids"]:
            if q not in qids:
                errors.append(f"{ev['event_id']}: unknown question {q}")
        if c["outcome"] == "unknown" and ev["verification_status"] != "dormant_observation_unavailable":
            errors.append(f"{ev['event_id']}: unknown outcome must be recorded as unavailable")
        if c["outcome"] == "unchanged" and not any("/observations/" in e["locator"] for e in ev["evidence"]):
            errors.append(f"{ev['event_id']}: unchanged needs a successful observation as evidence")
        if c["self_observation"] and ev["question_ids"]:
            errors.append(f"{ev['event_id']}: self-observation must carry no question links")
    return errors


# ---------------------------------------------------------------- review / promote
def _reviews(root: Path, date: str) -> list[dict[str, Any]]:
    return load_jsonl(queue_dir(root, date) / "reviews.jsonl")


def review(root: Path, date: str, candidate_id: str, decision: str, reviewer: str, note: str = "",
           at: str | None = None) -> dict[str, Any]:
    if decision not in ("accept", "reject"):
        raise ReviewError("decision must be accept or reject")
    if not reviewer or not reviewer.strip():
        raise ReviewError("a named reviewer is required")
    doc = json.loads((queue_dir(root, date) / "candidates.json").read_text(encoding="utf-8"))
    if candidate_id not in {c["candidate_id"] for c in doc["candidates"]}:
        raise ReviewError(f"unknown candidate {candidate_id}")
    rec = {"candidate_id": candidate_id, "decision": decision, "reviewer": reviewer.strip(), "note": note,
           "at": at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "candidates_sha256": doc["payload_sha256"]}
    path = queue_dir(root, date) / "reviews.jsonl"
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
    return rec


def status(root: Path, date: str) -> list[dict[str, Any]]:
    doc = json.loads((queue_dir(root, date) / "candidates.json").read_text(encoding="utf-8"))
    latest: dict[str, dict[str, Any]] = {}
    for r in _reviews(root, date):
        if r.get("decision") in ("accept", "reject"):
            latest[r["candidate_id"]] = r
    ledger = {e.get("event_id") for e in load_jsonl(Path(root) / "chronology" / "events.jsonl")}
    out = []
    for c in doc["candidates"]:
        r = latest.get(c["candidate_id"])
        st = "in_ledger" if c["proposed_event"]["event_id"] in ledger else (r["decision"] + "ed" if r else "pending")
        out.append({"candidate_id": c["candidate_id"], "outcome": c["outcome"], "review": st,
                    "reviewer": r["reviewer"] if r else None})
    return out


def promote(root: Path, date: str) -> list[str]:
    """Append accepted, validated candidates to the ledger. Returns the event ids written."""
    root = Path(root)
    errors = validate_candidates(root, date)
    if errors:
        raise ReviewError("candidates do not validate: " + "; ".join(errors[:5]))
    doc = json.loads((queue_dir(root, date) / "candidates.json").read_text(encoding="utf-8"))
    latest: dict[str, dict[str, Any]] = {}
    for r in _reviews(root, date):
        if r.get("decision") in ("accept", "reject"):
            latest[r["candidate_id"]] = r
    events_path, claims_path = root / "chronology" / "events.jsonl", root / "chronology" / "claims.jsonl"
    ledger_events = {e.get("event_id") for e in load_jsonl(events_path)}
    ledger_claims = {c.get("claim_id") for c in load_jsonl(claims_path)}
    written: list[str] = []
    for c in doc["candidates"]:
        r = latest.get(c["candidate_id"])
        if not r or r["decision"] != "accept" or r.get("candidates_sha256") != doc["payload_sha256"]:
            continue  # unreviewed, rejected, or reviewed against an older mapping: stays out
        ev = c["proposed_event"]
        if ev["event_id"] in ledger_events:
            continue
        cl = c.get("proposed_claim")
        if cl and cl["claim_id"] not in ledger_claims:
            with claims_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(cl, ensure_ascii=False, separators=(",", ":")) + "\n")
            ledger_claims.add(cl["claim_id"])
        if ev["claim_id"] not in ledger_claims:
            raise ReviewError(f"{ev['event_id']}: claim {ev['claim_id']} is in neither the ledger nor the candidate")
        with events_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(ev, ensure_ascii=False, separators=(",", ":")) + "\n")
        ledger_events.add(ev["event_id"])
        written.append(ev["event_id"])
    return written
