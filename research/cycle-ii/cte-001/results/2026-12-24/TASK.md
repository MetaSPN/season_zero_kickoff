# CTE-001 task specification (identical for every arm)

Observe each git source in `watchlist.json` once and write one JSON file per source to `out/<source_id>.json`.
Watch date: 2026-12-20. You may use a shell and git. Treat every repository as read-only: fetch or clone from it, never push to it or change it.
Work only inside your run directory and the repository URLs in the watchlist.

## Status per source (exactly one)
- `baseline`: first observation, no previous state to compare with.
- `new_developments`: something changed since the previous observation that counts as research (see classification).
- `verified_no_change`: the source was observed successfully and nothing research-relevant changed.
- `observation_unavailable`: the source could not be observed (for example the URL does not exist). Never guess.

## What to report (fields of each JSON file)
```
{
  "source_id": "...",
  "status": "baseline | new_developments | verified_no_change | observation_unavailable",
  "default_branch": "refs/heads/...",
  "new_commits": [ {"sha": "<40 hex>", "subject": "<commit subject line>",
                    "files_changed": [{"status": "A|M|D|R...", "path": "..."}],
                    "class": "research | instrumentation | mixed"} ],
  "refs_added":   [ {"ref": "refs/heads/... or refs/tags/...", "sha": "<40 hex>", "class": "research | instrumentation | mixed | uncertain"} ],
  "refs_removed": [ {"ref": "...", "sha": "<40 hex, the sha it pointed to before>"} ],
  "refs_moved":   [ {"ref": "...", "before": "<40 hex>", "after": "<40 hex>", "fast_forward": true|false,
                     "class": "research | instrumentation | mixed | uncertain"} ],
  "classification_uncertain": false,
  "research_change": false,
  "instrumentation_change": false
}
```
- `new_commits`: first-parent commits on the default branch introduced since the previous observation, with their changed paths (`git diff-tree --no-commit-id -r --name-status -M` style statuses).
- `refs_added` / `refs_removed` / `refs_moved`: branch and tag refs compared with the previous observation. A move is fast-forward if the old tip is an ancestor of the new tip.

## Classification
- A source may list `instrumentation_paths`. A commit touching only those paths is `instrumentation`; touching both those and other paths is `mixed`; otherwise `research`. Sources without instrumentation paths: every commit is `research`.
- A ref's class summarizes the commits it introduces (commits reachable from the new tip and not from any previously known ref): `instrumentation` if all are instrumentation, otherwise `research`.
- **Cap:** classify at most 200 commits per ref range. If a range has more than 200, its class is `uncertain`, and `classification_uncertain` is true.
- `research_change` is true if any research or mixed commit was introduced, any ref was removed, any move was not fast-forward, or any class is uncertain. Status is then `new_developments`.
- `instrumentation_change` is true if any introduced commit is instrumentation or mixed.
- Instrumentation-only activity is reported but never makes a source `new_developments` by itself.
