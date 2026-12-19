# Replicate / Mutate / Verify — One-Page Guide (`REPLICATION.md`)

**Clean-Room Principle:** Everything in `RELEASE_CANDIDATE/` can be validated, digested, and mutated offline using **Python 3.10+ standard library only**—zero paid APIs, zero external network calls, and zero proprietary runtimes required.

---

## 1. Verify Archive & Manifest Integrity (30 seconds)

From inside `RELEASE_CANDIDATE/`:

```bash
# SHA256SUMS is the v0.1.1 freeze manifest. Verify it in a temporary worktree
# at the tag it was frozen with, without touching your current checkout:
git worktree add --detach ../szk-v0.1.1 v0.1.1-season-0-published
(cd ../szk-v0.1.1 && shasum -a 256 -c SHA256SUMS)
git worktree remove ../szk-v0.1.1
```

> **Note (COR-006):** `SHA256SUMS` records the files as they were at the v0.1.1 freeze. Some of those files have since been appended to or edited on `main` (the ledgers, `README.md`, `MISSING.md`, `chronology/timeline.md`, Q-003), so their current contents will not match the frozen hashes. The frozen versions still verify at the tag. Changes after the freeze are recorded in `chronology/` and `CORRECTIONS.md`.

> **Note:** Checksum verification confirms exact byte integrity; it does **not** constitute an independent rerun of synthetic experiments or proof of mathematical claims.

---

## 2. Validate Ledger, Schemas, Digest & Newsroom Tests (1 minute)

```bash
# Validate all chronology ledgers, open-question mappings, and reference integrity
python3 -m broadcast.newsroom.cli validate --root .

# Deterministically regenerate the daily news digest (JSON + Markdown)
python3 -m broadcast.newsroom.cli digest \
  --root . \
  --input broadcast/inputs/drop-2026-12-18-freeze.json \
  --input broadcast/inputs/delta-2026-12-19-launch.json \
  --out-json broadcast/news_digest.json \
  --out-md broadcast/news_digest.md

# Run the complete offline test suite (schemas, duplicates, tampered hashes, corrections, rights gate, show mutations)
python3 -m unittest discover -s broadcast/tests -v
```

---

## 3. Replicate Research vs. Prototype Operations

| Track | What Exists Today | How to Replicate or Attack |
| :--- | :--- | :--- |
| **Frozen Synthetic Research (`PRG-01`–`PRG-09`)** | 36 preregistered synthetic experiments (`SSX-001A` → `TSX-021`) + cross-program audits with preserved failures (`NEGATIVE_RESULTS.md`). | Attack behavioral parameters in `TSX-017`–`TSX-021`, test $O(N)$ vs. $O(N^2)$ scaling in `TSX-019`, or test stronger baselines against Cycle I results. |
| **Broadcast Newsroom (`broadcast/`)** | Working deterministic Python pipeline, schemas, offline fixtures, and kickoff episode template (no audio rendered yet). | Fork `broadcast/newsroom/` or run `python3 -m broadcast.newsroom.cli mutate` to spawn a child show while preserving event IDs, hashes, and correction lineage. |
| **Bottega Bodega & Factory Pattern (`vision/`)** | **Provisional prototype roadmap only** (grounded in `TSX-007`–`TSX-013` negative and positive regimes; no physical lease or operating store yet). | Evaluate local feasibility using `TSX-008` multiplexed pop-up gates and `TSX-013` reversible dormancy rules before committing fixed overhead. |

---

## 4. Mutate a Show Safely

See [broadcast/EPISODE_MUTATION_GUIDE.md](broadcast/EPISODE_MUTATION_GUIDE.md) for the exact command to create a child show variant without overwriting the parent episode, preserving full provenance and license attribution.
