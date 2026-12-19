# Repository watcher (PREREG-001, milestone M1)

```bash
python3 -m broadcast.watch run --root .            # today's watch date (America/New_York)
python3 -m broadcast.watch run --root . --date 2026-12-20 --cache /var/cache/metaspn-watch
```

- **Sources:** `watchlist.json`. To add a researcher, add an entry with `source_id`, `label` and a public git `url`. No code change is needed.
- **Output:**
  - `deltas/<date>/<source_id>.json`: one hashed delta per source;
  - `deltas/<date>/summary.json`: the day's summary;
  - `state/<source_id>.json`: the last successful observation.
- **Status per source per day:**
  - `baseline`: first observation;
  - `new_developments`;
  - `verified_no_change`;
  - `observation_unavailable`: the previous state is kept.

  Statuses come only from git. Nothing is inferred and nothing is filled in.
- **What it records:**
  - refs added, removed and moved, with fast-forward checks;
  - new first-parent commits on the default branch, with subject, commit time and changed paths;
  - whether history was rewritten.

  No author identities are recorded beyond what each repository's commit subjects contain.
- **How it fetches:** plain `git` (`ls-remote`, then a bare mirror fetched with `--filter=blob:none`). No API tokens. Mirrors live outside the repository (`~/.cache/metaspn-watch` by default). The `open-goat/pequalnp-proofs` mirror was about 1.4 GB on first fetch.
- **Tests:** `python3 -m pytest broadcast/tests/test_watch.py` runs against local git remotes only.
