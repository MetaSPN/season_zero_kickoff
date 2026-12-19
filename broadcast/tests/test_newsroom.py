"""Offline test suite for MetaSPN Season 0 ledger validation, digest determinism, gates, and show mutations."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from broadcast.newsroom.digest import build_digest, render_digest_markdown
from broadcast.newsroom.episode import build_episode_package, mutate_episode_package
from broadcast.newsroom.validate import validate_event, validate_repository

ROOT = Path(__file__).resolve().parents[2]
INPUTS = ROOT / "broadcast/inputs"
FIXTURES = ROOT / "broadcast/fixtures"


class NewsroomPipelineTests(unittest.TestCase):
    def test_repository_ledger_and_references_valid(self) -> None:
        report = validate_repository(ROOT)
        self.assertTrue(report["valid"], f"Repository validation errors: {report['errors']}")
        self.assertGreaterEqual(report["counts"]["events"], 18)
        self.assertGreaterEqual(report["counts"]["questions"], 6)

    def test_deterministic_digest_and_no_duplicate_stories(self) -> None:
        inp1 = INPUTS / "drop-2026-12-18-freeze.json"
        inp2 = INPUTS / "delta-2026-12-19-launch.json"
        d1 = build_digest(ROOT, [inp1, inp2], digest_id="test-det", cutoff_utc="2026-12-19T05:00:00Z")
        d2 = build_digest(ROOT, [inp1, inp2, inp1], digest_id="test-det", cutoff_utc="2026-12-19T05:00:00Z")
        self.assertEqual(len(d1["stories"]), len(d2["stories"]))
        self.assertGreater(d2["manifest"]["duplicates_suppressed"], 0)
        d1_again = build_digest(ROOT, [inp1, inp2], digest_id="test-det", cutoff_utc="2026-12-19T05:00:00Z")
        self.assertEqual(d1["manifest"]["digest_sha256"], d1_again["manifest"]["digest_sha256"])
        self.assertEqual(render_digest_markdown(d1), render_digest_markdown(d1_again))

    def test_no_material_update_day(self) -> None:
        d = build_digest(ROOT, [FIXTURES / "fixture_no_updates.json"], digest_id="test-empty")
        self.assertTrue(d["no_material_update"])
        self.assertEqual(len(d["stories"]), 0)
        md = render_digest_markdown(d)
        self.assertIn("No Material Update Receipt", md)

    def test_missing_input_abstention(self) -> None:
        d = build_digest(ROOT, [FIXTURES / "does_not_exist.json"], digest_id="test-missing")
        self.assertTrue(d["no_material_update"])
        self.assertTrue(any("Missing declared input file" in g for g in d["completeness_gaps"]))

    def test_rights_visibility_and_private_path_gate(self) -> None:
        d = build_digest(ROOT, [FIXTURES / "fixture_mock_external_drop.json"], digest_id="test-mock")
        eids = {s["event_id"] for s in d["stories"]}
        self.assertIn("evt-mock-ext-001", eids)
        self.assertNotIn("evt-mock-private-leak", eids)
        self.assertEqual(d["manifest"]["events_gated_out"], 1)

        bad_path_event = {
            "schema_version": "0.1",
            "event_id": "evt-bad-path",
            "event_type": "claim_recorded",
            "claim_id": "clm-cycle1-001",
            "actor_ids": [],
            "question_ids": ["Q-003"],
            "occurred_at": None,
            "first_documented_at": None,
            "public_disclosed_at": None,
            "recorded_at": "2026-12-19T00:00:00Z",
            "time_precision": "unknown",
            "claim_type": "hypothesis",
            "verification_status": "unreviewed",
            "summary": "Leaks /Users/someone/secret.txt",
            "assumptions": [],
            "evidence": [{"locator": "/Users/someone/secret.txt", "sha256": None, "license": "unknown"}],
            "resource_receipt": None,
            "supersedes": [],
            "visibility": "public",
        }
        errs = validate_event(bad_path_event, root=ROOT, public_only=True)
        self.assertTrue(any("private local path" in e for e in errs))

    def test_tampered_hash_detected(self) -> None:
        tampered = {
            "schema_version": "0.1",
            "event_id": "evt-tampered",
            "event_type": "claim_recorded",
            "claim_id": "clm-cycle1-001",
            "actor_ids": [],
            "question_ids": ["Q-003"],
            "occurred_at": None,
            "first_documented_at": None,
            "public_disclosed_at": None,
            "recorded_at": "2026-12-19T00:00:00Z",
            "time_precision": "unknown",
            "claim_type": "empirically_observed",
            "verification_status": "internally_verified",
            "summary": "Event referencing a tampered SHA-256 hash",
            "assumptions": [],
            "evidence": [{
                "locator": "research/cycle-i/CORPUS_CONSOLIDATION_CYCLE_I.md",
                "sha256": "0" * 64,
                "license": "CC-BY-4.0-proposed",
            }],
            "resource_receipt": None,
            "supersedes": [],
            "visibility": "public",
        }
        errs = validate_event(tampered, root=ROOT, public_only=True)
        self.assertTrue(any("tampered sha256" in e for e in errs))

    def test_disputed_claim_and_unverified_math_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "disputed.json"
            p.write_text(json.dumps({
                "input_id": "tmp-disputed",
                "cutoff_utc": "2026-12-23T00:00:00Z",
                "events": [
                    {
                        "schema_version": "0.1",
                        "event_id": "evt-disputed-001",
                        "event_type": "claim_recorded",
                        "claim_id": "clm-tdo-001",
                        "actor_ids": ["act-x"],
                        "question_ids": ["Q-001"],
                        "occurred_at": None,
                        "first_documented_at": None,
                        "public_disclosed_at": None,
                        "recorded_at": "2026-12-23T00:00:00Z",
                        "time_precision": "unknown",
                        "claim_type": "disputed",
                        "verification_status": "disputed",
                        "summary": "Disputed claim regarding finite solver scaling.",
                        "assumptions": [],
                        "evidence": [{"locator": "MISSING.md", "sha256": None, "license": "unknown"}],
                        "resource_receipt": None,
                        "supersedes": [],
                        "visibility": "public",
                    },
                    {
                        "schema_version": "0.1",
                        "event_id": "evt-health-blocked",
                        "event_type": "claim_recorded",
                        "claim_id": "clm-tdo-001",
                        "actor_ids": ["act-x"],
                        "question_ids": ["Q-005"],
                        "occurred_at": None,
                        "first_documented_at": None,
                        "public_disclosed_at": None,
                        "recorded_at": "2026-12-23T00:00:00Z",
                        "time_precision": "unknown",
                        "claim_type": "exploratory",
                        "verification_status": "unreviewed",
                        "summary": "Unsupported claim that audio cures depression via clinical therapy.",
                        "assumptions": [],
                        "evidence": [{"locator": "MISSING.md", "sha256": None, "license": "unknown"}],
                        "resource_receipt": None,
                        "supersedes": [],
                        "visibility": "public",
                    },
                ],
            }), encoding="utf-8")
            d = build_digest(ROOT, [p], digest_id="test-gates")
            by_id = {s["event_id"]: s for s in d["stories"]}
            self.assertEqual(by_id["evt-disputed-001"]["editorial_gate"], "cleared_disputed")
            self.assertNotIn("evt-health-blocked", by_id)

    def test_correction_supersedes_old_claim(self) -> None:
        d = build_digest(
            ROOT,
            [FIXTURES / "fixture_mock_external_drop.json", FIXTURES / "fixture_correction.json"],
            digest_id="test-cor",
        )
        by_id = {s["event_id"]: s for s in d["stories"]}
        self.assertIn("evt-mock-cor-001", by_id["evt-mock-ext-001"]["superseded_by"])
        self.assertEqual(len(d["corrections"]), 1)

    def test_parent_child_episode_mutation_invariants(self) -> None:
        d = build_digest(
            ROOT,
            [INPUTS / "drop-2026-12-18-freeze.json", INPUTS / "delta-2026-12-19-launch.json"],
            digest_id="digest-2026-12-19",
            cutoff_utc="2026-12-19T05:00:00Z",
        )
        parent = build_episode_package(d)
        child = mutate_episode_package(
            parent=parent,
            child_show_id="lancaster-local-radio",
            child_episode_id="llr-s0-ep01",
            segment_order=["seg-01-internet-2-0-signal", "seg-06-bottega-q1-roadmap", "seg-08-closing-cta"],
            change_note="Local community focus",
            child_attribution="Lancaster Local Radio",
        )
        self.assertEqual(child["parent_episode_id"], parent["episode_id"])
        self.assertEqual(child["input_digest_sha256"], parent["input_digest_sha256"])
        self.assertEqual(child["source_evidence"], parent["source_evidence"])
        self.assertFalse(child["voice_and_instrument_rights"]["third_party_cloned_assets_permitted"])
        self.assertNotEqual(child["episode_id"], parent["episode_id"])
        with self.assertRaises(ValueError):
            mutate_episode_package(
                parent=parent,
                child_show_id="bad",
                child_episode_id=parent["episode_id"],
                segment_order=["seg-01-internet-2-0-signal"],
                change_note="Attempt overwrite",
                child_attribution="Bad",
            )


if __name__ == "__main__":
    unittest.main()
