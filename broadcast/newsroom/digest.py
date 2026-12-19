"""Deterministic newsroom digest generator with rights, deduplication, and editorial gates."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .validate import (
    has_private_path,
    load_jsonl,
    sha256_canonical_json,
    validate_event,
)

UNVERIFIED_MATH_CLAIM_RE = re.compile(
    r"\b(p\s*=\s*np\s+is\s+proved|math\s+has\s+been\s+solved|riemann\s+hypothesis\s+solved)\b",
    re.IGNORECASE,
)
HEALTH_TREATMENT_RE = re.compile(
    r"\b(cures?\s+(cancer|depression|anxiety|disease)|medical\s+treatment|clinical\s+therapy)\b",
    re.IGNORECASE,
)


def classify_epistemic_layer(ev: dict[str, Any]) -> str:
    ctype = ev.get("claim_type", "hypothesis")
    if ctype in {"formally_proved", "empirically_observed", "replicated", "failed_or_null"}:
        return "fact_or_observed_result"
    if ctype in {"synthetic_simulation", "source_reported", "disputed"}:
        return "bounded_claim"
    return "proposal_or_interpretation"


def evaluate_editorial_gate(ev: dict[str, Any]) -> tuple[str, str | None]:
    if ev.get("visibility") != "public":
        return "blocked_private", "Non-public visibility cannot enter public digest."
    if has_private_path(json.dumps(ev)):
        return "blocked_private", "Private local filesystem path detected."
    summary = ev.get("summary", "")
    if HEALTH_TREATMENT_RE.search(summary):
        return "blocked_health_safety", "Unverified medical or mental-health treatment claim blocked."
    vstatus = ev.get("verification_status", "unreviewed")
    if UNVERIFIED_MATH_CLAIM_RE.search(summary) and vstatus not in {"independently_replicated"}:
        return (
            "gated_watch_only",
            "Unverified sweeping mathematical claim gated to watch-only until primary source and formal proof are independently verified.",
        )
    if vstatus == "disputed":
        return "cleared_disputed", "Claim is actively disputed; counter-evidence must be presented alongside it."
    return "cleared", None


def falsification_criterion(ev: dict[str, Any]) -> str:
    if ev.get("event_type") == "correction":
        return "Further primary evidence showing the recorded correction itself is inaccurate."
    if ev.get("claim_type") == "source_reported":
        return "Inspection of the exact primary source URL and independent mathematical scope check."
    if ev.get("claim_type") == "synthetic_simulation":
        return "Independent adversarial parameter sweep or real-world empirical pilot disproving the simulated regime."
    if ev.get("claim_type") == "failed_or_null":
        return "A reproducible counter-experiment beating the strongest matched baseline under full lifecycle accounting."
    return "Independent clean-room replication or counterexample contradicting the stated scope."


def build_digest(
    root: Path,
    input_paths: list[Path],
    digest_id: str | None = None,
    cutoff_utc: str | None = None,
) -> dict[str, Any]:
    known_questions: dict[str, dict[str, Any]] = {}
    q_index_path = root / "open-questions/index.json"
    if q_index_path.exists():
        q_index = json.loads(q_index_path.read_text(encoding="utf-8"))
        for q in q_index.get("questions", []):
            known_questions[q["question_id"]] = q

    base_events = {e["event_id"]: e for e in load_jsonl(root / "chronology/events.jsonl")}
    relationships = load_jsonl(root / "chronology/relationships.jsonl")

    ingested_events: list[dict[str, Any]] = []
    source_input_hashes: list[dict[str, str]] = []
    completeness_gaps: list[str] = []
    attribution_set: set[str] = set()

    for p in input_paths:
        if not p.exists():
            completeness_gaps.append(f"Missing declared input file: {p.name}")
            continue
        payload = json.loads(p.read_text(encoding="utf-8"))
        source_input_hashes.append({
            "input_id": payload.get("input_id", p.name),
            "file": p.name,
            "sha256": sha256_canonical_json(payload),
        })
        for attr in payload.get("attribution", []):
            attribution_set.add(attr)
        for gap in payload.get("completeness_gaps", []):
            completeness_gaps.append(gap)
        if "events" in payload:
            for item in payload["events"]:
                if isinstance(item, str):
                    if item in base_events:
                        ingested_events.append(base_events[item])
                    else:
                        completeness_gaps.append(f"Referenced event_id '{item}' not found in chronology/events.jsonl")
                elif isinstance(item, dict):
                    ingested_events.append(item)
        if cutoff_utc is None and payload.get("cutoff_utc"):
            cutoff_utc = payload["cutoff_utc"]

    # Deduplicate deterministically by event_id (preserving latest revision if identical ID repeats)
    deduped: dict[str, dict[str, Any]] = {}
    duplicate_count = 0
    for ev in ingested_events:
        eid = ev.get("event_id")
        if not eid:
            completeness_gaps.append("Skipped malformed event missing event_id")
            continue
        if eid in deduped:
            duplicate_count += 1
            continue
        deduped[eid] = ev

    # Track superseded event IDs
    superseded_by: dict[str, list[str]] = {}
    for eid, ev in deduped.items():
        for old_id in ev.get("supersedes", []):
            superseded_by.setdefault(old_id, []).append(eid)

    stories: list[dict[str, Any]] = []
    corrections: list[dict[str, Any]] = []
    negative_results: list[dict[str, Any]] = []
    unresolved_questions: set[str] = set()
    event_hashes: dict[str, str] = {}
    gated_out_count = 0

    for eid in sorted(deduped.keys()):
        ev = deduped[eid]
        val_errors = validate_event(ev, root=root, public_only=False)
        if val_errors:
            completeness_gaps.extend(val_errors)
            gated_out_count += 1
            continue

        gate_status, gate_note = evaluate_editorial_gate(ev)
        if gate_status.startswith("blocked_"):
            completeness_gaps.append(f"Gated out {eid}: {gate_note}")
            gated_out_count += 1
            continue

        event_hashes[eid] = sha256_canonical_json(ev)
        resolved_qs = []
        for qid in ev.get("question_ids", []):
            if qid in known_questions:
                resolved_qs.append(qid)
                if known_questions[qid].get("status") != "resolved_by_accepted_criteria":
                    unresolved_questions.add(qid)
            else:
                completeness_gaps.append(f"Event {eid} references unknown question_id '{qid}'")

        story = {
            "event_id": eid,
            "claim_id": ev["claim_id"],
            "event_type": ev["event_type"],
            "epistemic_layer": classify_epistemic_layer(ev),
            "claim_type": ev["claim_type"],
            "verification_status": ev["verification_status"],
            "editorial_gate": gate_status,
            "editorial_gate_note": gate_note,
            "occurred_at": ev["occurred_at"],
            "recorded_at": ev["recorded_at"],
            "time_precision": ev["time_precision"],
            "question_ids": resolved_qs,
            "summary": ev["summary"],
            "assumptions": ev["assumptions"],
            "evidence": ev["evidence"],
            "superseded_by": sorted(superseded_by.get(eid, [])),
            "supersedes": ev["supersedes"],
            "falsifiable_by": falsification_criterion(ev),
        }
        stories.append(story)

        if ev["event_type"] == "correction":
            corrections.append({
                "event_id": eid,
                "supersedes": ev["supersedes"],
                "summary": ev["summary"],
            })
        if ev["claim_type"] == "failed_or_null":
            negative_results.append({
                "event_id": eid,
                "claim_id": ev["claim_id"],
                "summary": ev["summary"],
            })

    included_claims = {s["claim_id"] for s in stories}
    candidate_connections = [
        {
            "relationship_id": r["relationship_id"],
            "source_claim_id": r["source_claim_id"],
            "target_claim_id": r["target_claim_id"],
            "relationship_type": r["relationship_type"],
            "confidence": r["confidence"],
            "counterexamples": r["counterexamples"],
        }
        for r in relationships
        if r.get("visibility") == "public"
        and (r["source_claim_id"] in included_claims or r["target_claim_id"] in included_claims)
    ]

    no_material_update = len(stories) == 0
    if no_material_update:
        completeness_gaps.append("No material public updates in supplied inputs (explicit no-material-update receipt).")

    resolved_cutoff = cutoff_utc or "2026-12-19T00:00:00Z"
    resolved_id = digest_id or f"digest-{resolved_cutoff[:10]}"

    manifest = {
        "digest_version": "0.1",
        "source_inputs": source_input_hashes,
        "source_event_hashes": event_hashes,
        "duplicates_suppressed": duplicate_count,
        "events_gated_out": gated_out_count,
        "correction_lineage": {c["event_id"]: c["supersedes"] for c in corrections},
        "attribution": sorted(attribution_set) or ["Leo Guinan / MetaSPN Season 0"],
    }

    digest = {
        "schema_version": "0.1",
        "digest_id": resolved_id,
        "cutoff_utc": resolved_cutoff,
        "no_material_update": no_material_update,
        "manifest": manifest,
        "stories": stories,
        "corrections": corrections,
        "negative_results": negative_results,
        "candidate_connections": candidate_connections,
        "unresolved_questions": sorted(unresolved_questions),
        "completeness_gaps": sorted(set(completeness_gaps)),
        "resource_accounting": {
            "usd": 0.0,
            "tokens": 0,
            "cpu_seconds": None,
            "wall_clock_seconds": None,
            "storage_bytes": None,
            "measured_energy_joules": None,
            "human_minutes": None,
            "notes": "Offline deterministic Python stdlib digest; zero paid inference calls; physical energy unmeasured.",
        },
    }
    digest["manifest"]["digest_sha256"] = sha256_canonical_json(digest)
    return digest


def render_digest_markdown(digest: dict[str, Any]) -> str:
    lines: list[str] = [
        f"# MetaSPN Daily News Digest — `{digest['digest_id']}`",
        "",
        f"**Cutoff (UTC):** `{digest['cutoff_utc']}`  ",
        f"**Digest SHA-256:** `{digest['manifest']['digest_sha256']}`  ",
        f"**No Material Update:** `{digest['no_material_update']}`  ",
        f"**Stories:** `{len(digest['stories'])}` | **Corrections:** `{len(digest['corrections'])}` | **Negative Results:** `{len(digest['negative_results'])}` | **Duplicates Suppressed:** `{digest['manifest']['duplicates_suppressed']}`",
        "",
        "---",
        "",
    ]

    if digest["no_material_update"]:
        lines.extend([
            "## No Material Update Receipt",
            "",
            "No new cleared public events arrived for this digest window. Per MetaSPN newsroom discipline, no story was fabricated.",
            "",
        ])
    else:
        lines.append("## Stories (Provenance-Bound & Gated)")
        lines.append("")
        for s in digest["stories"]:
            sup_tag = f" *(SUPERSEDED BY: {', '.join(s['superseded_by'])})*" if s["superseded_by"] else ""
            lines.append(f"### `{s['event_id']}` — `{s['claim_type']}` / `{s['verification_status']}`{sup_tag}")
            lines.append(f"- **Epistemic Layer:** `{s['epistemic_layer']}` | **Gate:** `{s['editorial_gate']}`")
            if s["editorial_gate_note"]:
                lines.append(f"- **Gate Note:** {s['editorial_gate_note']}")
            lines.append(f"- **Questions Affected:** {', '.join(s['question_ids']) or 'none'}")
            lines.append(f"- **Summary:** {s['summary']}")
            lines.append(f"- **What Would Falsify/Change This:** {s['falsifiable_by']}")
            ev_locs = ", ".join(e["locator"] for e in s["evidence"])
            lines.append(f"- **Evidence:** {ev_locs}")
            lines.append("")

    if digest["corrections"]:
        lines.extend(["## Corrections & Superseding Lineage", ""])
        for c in digest["corrections"]:
            lines.append(f"- **`{c['event_id']}`** (supersedes `{', '.join(c['supersedes'])}`): {c['summary']}")
        lines.append("")

    if digest["negative_results"]:
        lines.extend(["## Preserved Negative & Null Findings", ""])
        for n in digest["negative_results"]:
            lines.append(f"- **`{n['event_id']}` (`{n['claim_id']}`):** {n['summary']}")
        lines.append("")

    if digest["candidate_connections"]:
        lines.extend(["## Candidate Cross-Program Connections", ""])
        for cc in digest["candidate_connections"]:
            lines.append(
                f"- **`{cc['relationship_id']}`** (`{cc['source_claim_id']}` -> `{cc['target_claim_id']}`, "
                f"`{cc['relationship_type']}`, confidence=`{cc['confidence']}`)"
            )
        lines.append("")

    lines.extend([
        "## Unresolved Questions & Completeness Gaps",
        "",
        f"- **Unresolved Questions:** {', '.join(digest['unresolved_questions']) or 'none'}",
    ])
    for g in digest["completeness_gaps"]:
        lines.append(f"- **Gap / Gate Notice:** {g}")
    lines.append("")
    lines.extend([
        "## Resource Accounting",
        "",
        f"- USD: `{digest['resource_accounting']['usd']}` | Tokens: `{digest['resource_accounting']['tokens']}` | Measured Energy (Joules): `{digest['resource_accounting']['measured_energy_joules']}` (`null` = unmeasured).",
    ])
    return "\n".join(lines) + "\n"
