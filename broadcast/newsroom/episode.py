"""Canonical episode package builder and non-destructive show mutator."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DEFAULT_SEGMENTS = [
    "seg-01-internet-2-0-signal",
    "seg-02-math-solved-provocation",
    "seg-03-own-research-drop",
    "seg-04-external-drops-capsule",
    "seg-05-open-questions-arena",
    "seg-06-bottega-q1-roadmap",
    "seg-07-factory-agency-loop",
    "seg-08-closing-cta",
]


def build_episode_package(
    digest: dict[str, Any],
    show_id: str = "future-radio",
    episode_id: str = "fr-s0-ep00-kickoff-inputs",
    version: str = "0.1.0",
    segment_ids: list[str] | None = None,
    template_path: str = "broadcast/future_radio_kickoff.template.md",
) -> dict[str, Any]:
    source_evidence = sorted({
        e["locator"]
        for s in digest.get("stories", [])
        for e in s.get("evidence", [])
    })
    return {
        "schema_version": "0.1",
        "show_id": show_id,
        "episode_id": episode_id,
        "version": version,
        "parent_episode_id": None,
        "segment_ids": list(segment_ids or DEFAULT_SEGMENTS),
        "input_digest_sha256": digest["manifest"]["digest_sha256"],
        "text_assets": [template_path, "broadcast/news_digest.md"],
        "media_references": [],
        "voice_and_instrument_rights": {
            "mode": "inputs_only_no_audio_rendered",
            "third_party_cloned_assets_permitted": False,
            "orchestration_mapping": {
                "winds": "Leonardo / inquiry and opening signal",
                "strings": "Borges / memory, archive, and counterpoint",
                "percussion": "Agnolo & the Unspoken Orchestra / rhythm, verification beats, and transitions",
            },
        },
        "attribution": list(digest["manifest"]["attribution"]),
        "source_evidence": source_evidence,
        "change_notes": ["Initial Season 0 kickoff input package (no screenplay or audio rendered yet)."],
        "cost_ledger": digest["resource_accounting"],
        "output_paths": ["broadcast/news_digest.json", "broadcast/news_digest.md"],
        "validation_status": "passed",
        "review_status": "draft_inputs_only",
    }


def mutate_episode_package(
    parent: dict[str, Any],
    child_show_id: str,
    child_episode_id: str,
    segment_order: list[str],
    change_note: str,
    child_attribution: str,
    locale: str = "en-US",
) -> dict[str, Any]:
    if not parent.get("episode_id"):
        raise ValueError("Parent episode package missing episode_id")
    if child_episode_id == parent["episode_id"]:
        raise ValueError("Child mutation must use a new episode_id and never overwrite parent")

    merged_attribution = list(parent.get("attribution", []))
    parent_credit = f"Mutated from {parent['show_id']}/{parent['episode_id']} (v{parent['version']})"
    if parent_credit not in merged_attribution:
        merged_attribution.append(parent_credit)
    if child_attribution and child_attribution not in merged_attribution:
        merged_attribution.append(child_attribution)

    child = {
        "schema_version": "0.1",
        "show_id": child_show_id,
        "episode_id": child_episode_id,
        "version": "0.1.0",
        "parent_episode_id": parent["episode_id"],
        "segment_ids": list(segment_order),
        "input_digest_sha256": parent["input_digest_sha256"],
        "text_assets": list(parent.get("text_assets", [])),
        "media_references": [],
        "voice_and_instrument_rights": {
            "mode": "child_station_local_rights_only",
            "locale": locale,
            "third_party_cloned_assets_permitted": False,
            "note": "Parent copyrighted voice/media assets are never auto-cloned; child station supplies its own cleared voice/media.",
        },
        "attribution": merged_attribution,
        "source_evidence": list(parent.get("source_evidence", [])),
        "change_notes": list(parent.get("change_notes", [])) + [change_note],
        "cost_ledger": dict(parent.get("cost_ledger", {})),
        "output_paths": [],
        "validation_status": "passed",
        "review_status": "draft_inputs_only",
    }
    return child


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
