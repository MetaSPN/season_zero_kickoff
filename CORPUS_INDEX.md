# MetaSPN Season 0 — Master Corpus Index

**Owner:** Leo Guinan  
**Historical Freeze Cutoff:** `2026-12-18T19:16:42-05:00` (`2026-12-19T00:16:42Z`, `America/New_York`)  
**Opening Day Launch Snapshot:** `2026-12-19` (`America/New_York`)  
**Update Policy:** Append-only after freeze; later research and corrections are recorded as superseding events, never retroactive edits to frozen evidence.

---

## 1. Snapshot Epochs

| Epoch | Date / Time (UTC) | Local Date / Time (`America/New_York`) | Scope |
| :--- | :--- | :--- | :--- |
| **Historical Freeze (Cycle I & Pre-Launch Programs)** | `2026-12-19T00:16:42Z` | `2026-12-18T19:16:42-05:00` | Frozen Cycle I (`SSX-001A` → `TSX-021`, no `TSX-022`), Temporal Dynamics v4.0/v4.1, OND/MET, OTC/CT/LOGIC-RAD, STO, Temporal Archaeology, Open Score, ACG/Factory/GAS, and Season Zero live pilot |
| **Launch Snapshot (MetaSPN Season 0)** | `2026-12-19T05:00:00Z` (planned) | `2026-12-19T00:00:00-05:00` (planned) | Public release candidate packaging, seeded Open Questions, Temporal Discovery Ledger v0.1, and Future Radio kickoff input bundle |
| **Post-Launch Updates** | `> 2026-12-19` | `> 2026-12-19` | Append-only event deltas, external research drops (only after source verification and clearance), independent replications, and corrections |

---

## 2. Cycle I Manifest Reconciliation (`sensor-solver-complexity-observatory`)

Cycle I was reported frozen from `SSX-001A` through `TSX-021` with 41 master entries, 35 sub-experiment manifests, 23 Phase I manifest files, and 365+ verified files. Independent verification against the actual tree on `2026-12-18` (EST) yields the following reconciled counts:

| Manifest Layer | Expected / Reported | Reconciled Actual | Status | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `CYCLE_I_MANIFEST.sha256` (master) | 41 entries | **41 / 41 OK** (`0` missing, `0` mismatch) | **VERIFIED** | SHA-256 of manifest verified; covers root syntheses, `MANIFEST.sha256`, and all 35 sub-experiment `SHA256SUMS` |
| Sub-experiment `SHA256SUMS` files | 35 manifests | **35 / 35 manifests; 336 / 336 entries OK** (`0` missing, `0` mismatch) | **VERIFIED** | Covers `ssx002a`, `ssx003b1`–`003c4`, `fni001a/b`, `gon001a`, `ttt001`, and `tsx001a`–`tsx021` |
| Phase I `MANIFEST.sha256` (raw paths) | 23 entries | **0 / 23 OK** (`23` path-missing as written) | **PATH-PREFIX DISCREPANCY** | All 23 entries retain historical `research/` prefix (e.g., `research/PHASE_I_READOUT.md`) from before the directory was renamed to `sensor-solver-complexity-observatory/`. Historical manifest left untouched. |
| Phase I `MANIFEST.sha256` (prefix mapped) | 23 entries | **23 / 23 OK** (`0` missing, `0` mismatch) | **VERIFIED (MAPPED)** | Stripping the historical `research/` prefix matches all 23 files byte-for-byte |
| **Unique verified files in Cycle I chain** | 365+ reported | **394 unique files** | **RECONCILED** | Exact deduplicated union across master manifest, 35 sub-manifests, and 23 prefix-mapped Phase I entries |

> **Epistemic Note:** Checksum verification binds bytes only. It confirms artifact immutability since freeze; it does **not** constitute an independent rerun, mathematical proof, or validation of behavioral assumptions.

---

## 3. Recovered Research Programs Inventory

All 61 top-level directories in the local observatory workspace were audited on `2026-12-18`. Below is the reconciled program-level inventory (excluding third-party git mirrors, runtime caches, and private/uncleared directories):

| Program ID | Program / Family | Primary Directories | Git / Freeze Identity | Completion Status (Primary Evidence) | Key Cleared Deliverables & Boundaries |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PRG-01` | **Cycle I: Sensor-Solver & Temporal-Social Economics (`SSCO`)** | `sensor-solver-complexity-observatory/` | Frozen `2026-12-18` (no git; SHA-256 chain) | **Complete & Frozen** (36 preregistered synthetic experiments; no `TSX-022`) | `CORPUS_CONSOLIDATION_CYCLE_I.md`, `THE_ECONOMICS_OF_ACCUMULATED_INTELLIGENCE.md`, `CYCLE_I_MANIFEST.sha256` (394 verified files). Synthetic simulations + exact accounting invariants; no asymptotic P vs NP claim. |
| `PRG-02` | **Paper 0 / Temporal Dynamics Monograph (`v4.0`–`v4.1`)** | `papers/`, `release/`, `validation/`, `temporal_dynamics/`, `dynamics-of-tractability/` | `dynamics-of-tractability`: `main@724e280` (clean, `2026-12-06`) | **Complete & Frozen** (`v4.1.0` claim-oriented package) | `papers/monograph-temporal-dynamics.md`, `papers/paper-0-foundations/draft.md`, 43-claim registry, `REP-01`..`REP-10`. Note: `archive/v4.0_freeze/SHA256SUMS.json` has 2 missing legacy paths (recorded in `CORRECTIONS.md`). |
| `PRG-03` | **Temporal Dynamics Observatory (P vs NP Research Watch)** | `snapshots/`, `evidence/`, `reports/daily/`, `state/`, `scripts/` | Active baseline `2026-11-30`–`2026-12-03`; dormant `2026-12-04`–`2026-12-18` | **Operational (Dormant)** — 13 consecutive dormant calendar days (`15` runs) due to environment DNS restriction | Dated snapshots (`2026-11-30` to `2026-12-18`), dormancy & connectivity receipts (`0` network bytes, `0.29s` wall clock, `measured_energy_joules: "unknown"`). Does not claim to solve P vs NP. |
| `PRG-04` | **Observer Network Dynamics (`OND`) & Metrology (`MET`)** | `observer-network-dynamics/`, `observer-network-communication/`, `observer-network-transformation/`, `observer-network-discovery/`, `temporal-observer-networks/`, `observer-network-metrology/` | `main@9fba382`, `072f61c`, `8116a22`, `c5a76a1`, `54f17f0`, `ccd4209` (all clean, `2026-12-10`–`2026-12-12`) | **Terminal / Frozen** (`OND-002D`, `OND-004B–E`, `MET-001D` unstarted/not authorized) | `CONSOLIDATION-OND-002.md`, `CONSOLIDATION-OND-004.md`, `CONSOLIDATION-MET-001.md` (`MET-001C` accepted negative result). |
| `PRG-05` | **Observational Tractability (`OTC`, `CT-001`, `CT-001A`, `LOGIC-RAD`, `RO`)** | `observational-tractability-chamber/`, `ct001_tractability_chamber/`, `ct001a_robustness_audit/`, `logic-rad-001/`, `logic-rad-002/`, `resolution-observatory/`, `ro-stage1-verification/`, `observational-resolution-dynamics/`, `feasible-future-dynamics/`, `knowledge-persistence-dynamics/` | `otc@ea0dc21`, `logic-rad-002@9aed82e` (`31/31` manifest OK), `ro-stage1@355103d`, `ord@46320dc`, `ffd@3c1c54a`, `kpd@4c465fb` (all clean) | **Frozen / Gated** (`ORD-001C–F`, `KPD-001B–F` registered, unexecuted) | Strict epistemic boundaries (`EPISTEMIC_BOUNDARIES.md`), `LOGIC-RAD-002` terminal archival receipt, `CT-001A` robustness audit, `FFD-001B` NP-completeness check, `KPD-001A` design review. |
| `PRG-06` | **Structural Transfer Observatory (`STO`)** | `structural-transfer-observatory/` | `main@6805e82` (clean, `2026-12-14`) | **Phase II Complete / Gated** (`STO-002A` unexecuted; `STO-003B` documented qualification failure) | `PHASE-II-OBSERVATION-FIRST-REPORT.md`, `sto-003/PREREGISTRATION.sha256` (`1/1` OK), `sto-c/PREREGISTRATION-003C.sha256` (`1/1` OK), 7-family atlas (0 physically measured), `STO-001C` corrected. |
| `PRG-07` | **Temporal Archaeology & Open Score** | `temporal-archaeology/`, `open-score/` | `temporal-archaeology@4255cc8` (`v1.0.0`, 64 tests, `TA001–TA041`), `open-score@e7b1e99` (clean) | **Frozen / Dormant** (`open-score` stopped after `OS-003B`) | Voynich/historical-control observer calibration framework (no decipherment claim). `open-score` explicitly records White Mirror connection as an unverified *proposal* (`SOURCE_PROVENANCE.md`), metadata-only, no book text redistributed. |
| `PRG-08` | **Autonomous Capability Growth (`ACG`), Factory Games, GAS & Season Zero Pilot** | `autonomous-capability-growth/`, `acg-002*`, `factory-*`, `capability-*`, `self-replacement-game/`, `mcp-*`, `provider-harness/`, `hashference-*`, `gas-*`, `season-zero/`, `season-zero-live/`, `tac-*` | 19 clean git repos + `autonomous-capability-growth@78d7985` (2 untracked `__pycache__` dirs only) | **Complete / Frozen** (`GAS` dormant; `SEASON-ZERO-002` Phase 4 complete) | Full-cost accounting across factory generation/evolution/reconstruction/coordination, capability repair/exchange, and `SEASON-ZERO-002` heterogeneous collective composition (`5/5` valid at `0.078 cr` vs `claude_haiku` `4/5` at `1.183 cr`). |
| `PRG-09` | **Cross-Program Literature Audit (`CROSS-RAD-001`)** | `cross-program-literature-audit/` | `main@2314e28` (clean, `2026-12-08`) | **Complete & Frozen** | `LITERATURE_AUDIT_REPORT.md` — explicitly records **zero novel mathematical theorems** in OTC propositions relative to classical literature; preserves contradictory evidence register. |

---

## 4. Excluded / Private / Inaccessible Items

- **Excluded for Privacy & Third-Party Rights:** `research-relationship-agent/` (dirty working tree containing researcher dossiers on real individuals), `mirrors/` (55,795 third-party mirrored files), `more-than-enough/` and `music-video-factory/` (media production scripts and third-party/rendered assets awaiting separate rights clearance), `state/research.duckdb` (`6.1 GB` local database), `.venv/`, `.pytest_cache/`.
- **Inaccessible / Missing from Workspace:** See [MISSING.md](MISSING.md) for Walter's original source, other December-drop participants, `~/future-radio-*`, `Fold Studio`, `StoryScout`, the Dec 16 research companion, and any sibling repositories outside the workspace.
