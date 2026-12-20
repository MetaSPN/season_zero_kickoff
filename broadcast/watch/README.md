# Repository watcher (PREREG-001, milestone M1)

```bash
python3 -m broadcast.watch run --root .            # today's watch date (America/New_York)
python3 -m broadcast.watch run --root . --date 2026-12-20 --cache /var/cache/metaspn-watch --human-minutes 0
```

- **Sources:** `watchlist.json`. To add a researcher, add an entry with `source_id`, `label` and a public git `url`. No code change is needed.
- **Output, immutable per run:** `observations/<date>/<run_id>/<source_id>.json` and `observations/<date>/<run_id>/receipt.json`.
  - A rerun on the same date adds a new run directory and never overwrites an earlier one.
  - `daily/<date>.json` is derived from every run of that date, using the most informative status.
  - `state/<source_id>.json` advances only when an observation succeeds.
  - `state/receipt_head.json` chains the receipts.
- **Status per source per run:** `baseline`, `new_developments`, `verified_no_change`, or `observation_unavailable`. Statuses come only from git. Nothing is inferred or filled in.
- **Single writer:** a run takes an exclusive lock on `state/.lock`. A concurrent run exits with code 3 and writes nothing. State, observations, the daily view and receipts are written atomically (temp file, then rename).
- **Truncation:** when a commit range is capped (200 commits), its classification is `uncertain` and counts as a research change (`classification_uncertain: true`). Unseen commits are never assumed to be instrumentation.
- **Failure isolation:** a failure at any stage (fetch, refs, analysis) makes that one source `observation_unavailable`, with `failed_stage` recorded. The other sources still run, and that source's state is kept.
- **Observation boundary:** stated in every observation. Observed: refs, plus first-parent default-branch commits with time, subject and changed paths. **Not observed:**
  - GitHub releases beyond their tags;
  - pull requests, reviews, issues and discussions;
  - CI and other platform metadata;
  - file contents;
  - author identities.
- **Instrumentation is separated from research:** a source can list `instrumentation_paths`.
  - A commit touching only those paths is classed `instrumentation`, is reported, and is never counted as a research development.
  - Mixed commits count as research.

  For this repository, the watcher's own code, tests, outputs and the PREREG-001 log are instrumentation. This keeps the station from observing its own activity as convergence.
- **CTE-001 receipt per run:**
  - watcher version hash and watchlist hash;
  - input state hashes and output observation hashes;
  - completeness and failures;
  - cold or warm cache per source;
  - cost in the repository's `cost_receipt` fields: wall and CPU seconds (including git), storage bytes, approximate network transfer (mirror growth), USD 0, energy null, and `--human-minutes` when given;
  - the parent receipt hash.

  Timing covers everything through the daily view. Only serializing the receipt itself (milliseconds) is outside the clock.
- **Acquisition receipts** (`acquisition/`) record what it cost to *acquire* a capability: design, implementation, review, tests, instrumentation, integration. They are kept separate from the per-run operating receipts. Each new version is a new file; earlier versions are never edited.

  Hashference compatibility is unverified, because no spec is in this repository.
- **Tests:** `python3 -m pytest broadcast/tests/test_watch.py` runs against local git remotes only.
