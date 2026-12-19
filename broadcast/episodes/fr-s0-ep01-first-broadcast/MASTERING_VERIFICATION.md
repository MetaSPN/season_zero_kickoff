# Future Radio: The First Broadcast (Draft 0.1) — Primary-Artifact Verification

**Verified At (UTC):** `2026-12-19T04:40:00Z` (`2026-12-18T23:40:00-05:00`, `America/New_York`)  
**Bound Episode ID:** `fr-s0-ep01-first-broadcast` (child of `fr-s0-ep00-kickoff-inputs`)  
**Genesis ZIP Integrity:** Untouched (`450b56718258caf0ede35f62f11471442968fe93be71f7117e158bf221131349`)

## 1. Byte-Verified Appendix A Fact Check

| Script Claim (Draft 0.1) | Primary Artifact Checked | Verification Result |
| :--- | :--- | :--- |
| `394` unique verified Cycle I files (`41` master entries, `35` sub-manifests / `336` entries, `23` path-normalized Phase I entries) | `PRIVATE_ARCHIVE/CORPUS_MANIFEST_AUDIT.json` | **MATCH (EXACT)** |
| `57` candidate files including `SHA256SUMS` (`56` hashed + `SHA256SUMS`) | `RELEASE_CANDIDATE/SHA256SUMS` & public ZIP | **MATCH (EXACT)** |
| `13` initial claims, `34` negative-results/boundary rows, `0` independently replicated, `0` new formally proved | `RELEASE_CANDIDATE/chronology/claims.jsonl` & `NEGATIVE_RESULTS.md` | **MATCH (EXACT)** |
| `5` correction records; digest `digest-2026-12-19-season-0-genesis` (`acfd1d9e9293189cf852283fc12e975369f12cf8a0cf5f81b15c6052af487e26`) | `RELEASE_CANDIDATE/broadcast/news_digest.json` | **MATCH (EXACT)** |
| `6` seeded open questions (`Q-001`–`Q-006`), status checked `2026-12-18` | `RELEASE_CANDIDATE/open-questions/index.json` | **MATCH (EXACT)** |
| Public ZIP SHA-256 `450b56718258caf0ede35f62f11471442968fe93be71f7117e158bf221131349` | `metaspn-season-0-release-candidate-2026-12-19.zip` | **MATCH (EXACT)** |
| Walter & external December drops unverified / watch-only | `RELEASE_CANDIDATE/MISSING.md` (`MIS-001`, `MIS-002`) | **MATCH (EXACT)** |
| Physical energy unmeasured (`null` / blank line) | `RELEASE_CANDIDATE/research/EVIDENCE_ENVELOPES.json` | **MATCH (EXACT)** |
| **Geography check (Segment 06):** `"Lancaster, Ohio, area"` | `RELEASE_CANDIDATE/vision/BOTTEGA_Q1_ROADMAP.md` | **CONFIRMED (`2026-12-19T14:42:04Z`)** — Leo Guinan confirmed **Lancaster, Ohio**; aligned across `BOTTEGA_Q1_ROADMAP.md`, `FUNDRAISING_READINESS.md`, `METASPN_SEASON_0.md`, `README.md`, `future_radio_kickoff.template.md`, `timeline.md`, and `forecasts_and_outcomes.jsonl`. |

## 2. Pre-Mastering Release Gates

- [x] Operator confirmation on **Lancaster, Ohio** (`2026-12-19T14:42:04Z`).
- [x] G5 privacy/rights/publication sign-off by Leo Guinan (`2026-12-19T14:42:04Z`, `evt-20261219-signoff-001`).
- [ ] Optional replacement of Segment 05 (`genesis.external_capsules`) if Walter's or other external primary sources are verified and cleared before broadcast.
- [ ] Voice/music rights clearance before any audio rendering or public distribution.
- [ ] Append `public_disclosed_at` event once pushed to a live public URL.
