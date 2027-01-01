# Delta mapping and review queue (PREREG-001, milestone M2)

```bash
python3 -m broadcast.mapping map      --root . --date 2026-12-24   # write queue/<date>/candidates.json and validate it
python3 -m broadcast.mapping status   --root . --date 2026-12-24   # pending / accepted / rejected / in_ledger, per candidate
python3 -m broadcast.mapping review   --root . --date 2026-12-24 cand-20261224-emad-dot-product --decision accept --reviewer Leo --note "..."
python3 -m broadcast.mapping promote  --root . --date 2026-12-24   # append accepted candidates to chronology/
```

- **Input:** the watcher's daily view (`broadcast/watch/daily/<date>.json`) and the per-run observation it names. The mapper reads only what the watcher observed.
- **Output:** one candidate per watched source per day, in `queue/<date>/candidates.json`. Each holds a proposed ledger event, plus the source's claim if the ledger doesn't have it yet. Mapping is deterministic: the same inputs give the same bytes and the same `payload_sha256`.
- **Outcomes:** `changed` (new developments or a baseline), `unchanged` (a successful observation that nothing moved; the observation file is the evidence), `unknown` (unavailable or missing). Unknown is recorded as `dormant_observation_unavailable`, never as unchanged.
- **Nothing enters unreviewed.** `promote` writes only candidates whose latest decision in `reviews.jsonl` is `accept`, by a named reviewer, against the current `payload_sha256`. If the mapping is redone, earlier accepts no longer count. `reviews.jsonl` is append-only.
- **Mapping config:** `sources.json` (status `proposed`, pending Leo). It gives each source a claim id, actors and question links, with a one-line rationale. The link is a judgment, so it is reviewed with each candidate. Sources with no entry, and changes with no question link, are listed under `unmapped`.
- **Self-observation:** this repository is mapped with no question links, so the station cannot observe itself into apparent convergence (as in the watcher's instrumentation rule).
- **Commit subjects** are quoted as the source wrote them, capped at 120 characters, and not checked.
- **Tests:** `python3 -m pytest broadcast/tests/test_mapping.py`.
