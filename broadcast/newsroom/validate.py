"""Deterministic validation for MetaSPN chronology, questions, hashes, and rights gates."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

EVENT_TYPES = {
    "claim_recorded", "forecast", "outcome", "verification",
    "correction", "relationship", "question_update",
}
TIME_PRECISIONS = {"second", "minute", "hour", "day", "month", "year", "unknown"}
CLAIM_TYPES = {
    "formally_proved", "empirically_observed", "replicated", "synthetic_simulation",
    "exploratory", "source_reported", "proposal", "failed_or_null",
    "disputed", "unresolved", "hypothesis",
}
VERIFICATION_STATUSES = {
    "unreviewed", "internally_verified", "independently_replicated",
    "verified_with_correction", "disputed", "falsified", "dormant_observation_unavailable",
}
VISIBILITIES = {"public", "private", "restricted"}
RELATIONSHIP_TYPES = {
    "same_under_assumptions", "partial_overlap", "generalization", "specialization",
    "independent_rediscovery", "transfer", "contradiction", "unknown",
}
FORECAST_STATUSES = {
    "unresolved", "resolved_positive", "resolved_negative", "resolved_partial", "cancelled",
}
QUESTION_CATEGORIES = {
    "formal_conjecture", "empirical_target", "engineering_challenge", "normative_question",
}
QUESTION_STATUSES = {
    "open", "partial_progress", "candidate_resolution",
    "verified_within_scope", "disputed", "resolved_by_accepted_criteria",
}
PRIVATE_PATH_PATTERNS = [
    re.compile(r"/Users/[^/\s]+"),
    re.compile(r"/home/[^/\s]+"),
    re.compile(r"C:\\Users\\[^\\\s]+"),
]
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_canonical_json(obj: Any) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    if not path.exists():
        return records
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{idx}: invalid JSON: {exc}") from exc
    return records


def has_private_path(text: str) -> bool:
    return any(p.search(text) for p in PRIVATE_PATH_PATTERNS)


def validate_event(ev: dict[str, Any], root: Path | None = None, public_only: bool = True) -> list[str]:
    errors: list[str] = []
    required = [
        "schema_version", "event_id", "event_type", "claim_id", "actor_ids",
        "question_ids", "occurred_at", "first_documented_at", "public_disclosed_at",
        "recorded_at", "time_precision", "claim_type", "verification_status",
        "summary", "assumptions", "evidence", "resource_receipt", "supersedes", "visibility",
    ]
    for field in required:
        if field not in ev:
            errors.append(f"event {ev.get('event_id', '?')}: missing required field '{field}'")
    if ev.get("schema_version") != "0.1":
        errors.append(f"event {ev.get('event_id', '?')}: unsupported schema_version '{ev.get('schema_version')}'")
    if ev.get("event_type") not in EVENT_TYPES:
        errors.append(f"event {ev.get('event_id', '?')}: invalid event_type '{ev.get('event_type')}'")
    if ev.get("time_precision") not in TIME_PRECISIONS:
        errors.append(f"event {ev.get('event_id', '?')}: invalid time_precision '{ev.get('time_precision')}'")
    if ev.get("claim_type") not in CLAIM_TYPES:
        errors.append(f"event {ev.get('event_id', '?')}: invalid claim_type '{ev.get('claim_type')}'")
    if ev.get("verification_status") not in VERIFICATION_STATUSES:
        errors.append(f"event {ev.get('event_id', '?')}: invalid verification_status '{ev.get('verification_status')}'")
    if ev.get("visibility") not in VISIBILITIES:
        errors.append(f"event {ev.get('event_id', '?')}: invalid visibility '{ev.get('visibility')}'")
    if public_only and ev.get("visibility") != "public":
        errors.append(f"event {ev.get('event_id', '?')}: non-public visibility '{ev.get('visibility')}' in public ledger")
    if has_private_path(json.dumps(ev)):
        errors.append(f"event {ev.get('event_id', '?')}: private local path detected")

    for item in ev.get("evidence", []):
        loc = item.get("locator", "")
        if not loc:
            errors.append(f"event {ev.get('event_id', '?')}: evidence missing locator")
        h = item.get("sha256")
        if h is not None:
            if not isinstance(h, str) or not SHA256_RE.match(h):
                errors.append(f"event {ev.get('event_id', '?')}: invalid sha256 '{h}'")
            elif root is not None and not loc.startswith(("http://", "https://")):
                target = root / loc
                if not target.exists():
                    errors.append(f"event {ev.get('event_id', '?')}: evidence file missing '{loc}'")
                else:
                    actual = sha256_file(target)
                    if actual != h:
                        errors.append(
                            f"event {ev.get('event_id', '?')}: tampered sha256 for '{loc}' (expected {h}, got {actual})"
                        )
    return errors


def validate_repository(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    events = load_jsonl(root / "chronology/events.jsonl")
    claims = load_jsonl(root / "chronology/claims.jsonl")
    rels = load_jsonl(root / "chronology/relationships.jsonl")
    forecasts = load_jsonl(root / "chronology/forecasts_and_outcomes.jsonl")

    q_index_path = root / "open-questions/index.json"
    if not q_index_path.exists():
        errors.append("missing open-questions/index.json")
        question_ids: set[str] = set()
    else:
        q_index = json.loads(q_index_path.read_text(encoding="utf-8"))
        question_ids = set()
        for q_entry in q_index.get("questions", []):
            qid = q_entry["question_id"]
            qfile = root / "open-questions" / q_entry["file"]
            if not qfile.exists():
                errors.append(f"question {qid}: missing file {q_entry['file']}")
                continue
            qdoc = json.loads(qfile.read_text(encoding="utf-8"))
            if qdoc.get("category") not in QUESTION_CATEGORIES:
                errors.append(f"question {qid}: invalid category")
            if qdoc.get("status") not in QUESTION_STATUSES:
                errors.append(f"question {qid}: invalid status")
            question_ids.add(qid)

    claim_ids: set[str] = set()
    for c in claims:
        cid = c.get("claim_id")
        if cid in claim_ids:
            errors.append(f"duplicate claim_id '{cid}'")
        claim_ids.add(cid)
        if c.get("claim_type") not in CLAIM_TYPES:
            errors.append(f"claim {cid}: invalid claim_type")
        if c.get("verification_status") not in VERIFICATION_STATUSES:
            errors.append(f"claim {cid}: invalid verification_status")
        for qid in c.get("question_ids", []):
            if qid not in question_ids:
                errors.append(f"claim {cid}: unknown question_id '{qid}'")

    event_ids: set[str] = set()
    for ev in events:
        eid = ev.get("event_id")
        if eid in event_ids:
            errors.append(f"duplicate event_id '{eid}'")
        event_ids.add(eid)
        errors.extend(validate_event(ev, root=root, public_only=True))
        if ev.get("claim_id") not in claim_ids:
            errors.append(f"event {eid}: unknown claim_id '{ev.get('claim_id')}'")
        for qid in ev.get("question_ids", []):
            if qid not in question_ids:
                errors.append(f"event {eid}: unknown question_id '{qid}'")

    for ev in events:
        for sup in ev.get("supersedes", []):
            if sup not in event_ids:
                errors.append(f"event {ev.get('event_id')}: supersedes unknown event_id '{sup}'")

    for r in rels:
        rid = r.get("relationship_id")
        if r.get("relationship_type") not in RELATIONSHIP_TYPES:
            errors.append(f"relationship {rid}: invalid relationship_type")
        if r.get("source_claim_id") not in claim_ids:
            errors.append(f"relationship {rid}: unknown source_claim_id '{r.get('source_claim_id')}'")
        if r.get("target_claim_id") not in claim_ids:
            errors.append(f"relationship {rid}: unknown target_claim_id '{r.get('target_claim_id')}'")

    for f in forecasts:
        fid = f.get("forecast_id")
        if f.get("status") not in FORECAST_STATUSES:
            errors.append(f"forecast {fid}: invalid status")
        if f.get("claim_id") not in claim_ids:
            errors.append(f"forecast {fid}: unknown claim_id '{f.get('claim_id')}'")

    return {
        "valid": len(errors) == 0,
        "counts": {
            "events": len(events),
            "claims": len(claims),
            "relationships": len(rels),
            "forecasts": len(forecasts),
            "questions": len(question_ids),
        },
        "errors": errors,
        "warnings": warnings,
    }
