# Corrections and Superseding Events Log

**Policy:** Historical files, frozen manifests, and past assertions are **never** silently edited or deleted. All errors, path discrepancies, commit mismatches, and scientific downgrades are appended here and recorded as explicit `correction` events in `chronology/events.jsonl` with `supersedes` pointers.

---

## Active Corrections (as of `2026-12-18` Freeze / `2026-12-19` Launch Snapshot)

| Correction ID | Date Recorded (UTC) | Affected Program / Artifact | Issue Identified | Resolution & Current Status | Linked Event ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `COR-001` | `2026-12-19T00:20:00Z` | `sensor-solver-complexity-observatory/MANIFEST.sha256` (Phase I) | All 23 entries in the frozen Phase I manifest carry the historical directory prefix `research/` (e.g., `research/PHASE_I_READOUT.md`), causing raw `shasum -a 256 -c MANIFEST.sha256` inside `sensor-solver-complexity-observatory/` to report 23 missing files. | **Historical file left untouched.** Verified that stripping the `research/` prefix matches **23/23 files byte-for-byte** (`0` mismatches). Documented in `CORPUS_INDEX.md` and `PRIVATE_ARCHIVE/CORPUS_MANIFEST_AUDIT.json`. | `evt-cor-001` |
| `COR-002` | `2026-12-19T00:20:00Z` | `sensor-solver-complexity-observatory/CORPUS_CONSOLIDATION_CYCLE_I.md` | Summary line states `365+ verified files` and `23/23 Phase I MANIFEST.sha256 files`. | Reconciled against actual tree: there is `1` Phase I `MANIFEST.sha256` containing `23` file entries, `35` sub-experiment `SHA256SUMS` containing `336` entries, and `41` master entries in `CYCLE_I_MANIFEST.sha256`, yielding **394 unique verified files**. Original frozen document left untouched. | `evt-cor-002` |
| `COR-003` | `2026-12-14T00:00:00Z` (ingested `2026-12-19T00:20:00Z`) | `structural-transfer-observatory` (`STO-001C`) | `PHASE-II-OBSERVATION-FIRST-REPORT.md` records that `STO-001C`'s previously committed numbers were wrong. | Corrected inside `structural-transfer-observatory` commit `6805e82`; recorded here so downstream consumers do not cite pre-correction `STO-001C` values. | `evt-cor-003` |
| `COR-004` | `2026-12-12T00:00:00Z` (ingested `2026-12-19T00:20:00Z`) | `open-score/STATUS.md` | Reopening brief referenced commit `2934237`, which does not exist in the repository (`git cat-file -t 2934237` fails). | Recorded transparently in `open-score/STATUS.md`; actual base commit is `11a31a0` (HEAD `e7b1e99`). | `evt-cor-004` |
| `COR-005` | `2026-12-19T00:20:00Z` | `archive/v4.0_freeze/SHA256SUMS.json` | Manifest references 2 legacy relative paths not present at workspace root. | Recorded as unresolved legacy path mismatch in `CORPUS_INDEX.md`; `papers/monograph-temporal-dynamics.md` and `release/RESEARCH_PACKAGE.md` verified directly by SHA-256. | `evt-cor-005` |
| `COR-006` | `2026-12-19T20:02:18Z` (found `2026-12-19T20:30:00Z`) | `SHA256SUMS` (release checksums, v0.1.1 freeze) | PR #1 (Cycle II seed, merge `d4b03d1`) changed 7 files that `SHA256SUMS` covers (`MISSING.md`, `README.md`, `chronology/claims.jsonl`, `chronology/events.jsonl`, `chronology/relationships.jsonl`, `chronology/timeline.md`, `open-questions/questions/Q-003.json`) while the docs implied the manifest verifies `main`. `shasum -c SHA256SUMS` on `main` therefore reports 7 failures. | **Frozen manifest left untouched.** Verified 57/57 OK at tag `v0.1.1-season-0-published` (`6685be3`). `REPLICATION.md` step 1 now verifies at that tag in a temporary git worktree, and the README release map points there. `SHA256SUMS` covers the frozen versions of those files; their later contents on `main` are recorded in the append-only ledger. | `evt-cor-006` |

---

## How to Submit a Correction

1. Never alter historical hashes, raw logs, or frozen reports.
2. Open an issue or PR adding a new `correction` event to `chronology/events.jsonl` referencing the exact `event_id` or `claim_id` in `supersedes`.
3. Provide primary reproducible evidence (hash, script, counterexample, or authoritative citation).
4. Run `python3 -m broadcast.newsroom.cli validate` to confirm referential integrity and append a human-readable row to this file.
