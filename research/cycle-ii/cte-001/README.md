# CTE-001 harness (zero paid services)

```bash
python3 research/cycle-ii/cte-001/build_snapshot.py --mirrors ~/.cache/metaspn-watch --out /tmp/cte001
python3 research/cycle-ii/cte-001/score.py --key /tmp/cte001/answer_key.json --obs <dir of <source_id>.json> --out score.json
```

- **`build_snapshot.py`** copies the watched mirrors with hardlinks and resets them to the exact day-0 baseline refs. It then plants scripted changes with git plumbing and fixed timestamps, which makes the planted commits reproducible from the same base. Finally it writes:
  - `inputs/state/`: the previous observation every arm receives;
  - `inputs/watchlist.json`: the task's sources, as local remotes plus one planted unreachable source;
  - `answer_key.json`: the expected results, from the plan itself. The watcher is never consulted.
- **Planted changes:**
  - **dot-product:** 2 default-branch commits, a new branch, a deleted branch, a non-fast-forward branch move.
  - **Season Zero:** an instrumentation-only commit; a mixed commit; a 205-commit instrumentation-only branch over the 200 cap, which should be classed `uncertain`.
  - **pequalnp:** unchanged, so it should be `verified_no_change`.
  - **Unreachable source:** should be `observation_unavailable`.
- **`answer_key.json`** sha256: `815feb386520e6b5939e0fc2a46b28304aff8eeac3ebe03f1dfc37ec85b9de53`.
- **`score.py`** grades any arm's per-source observations (the watcher's schema) against the key. It reports:
  - status;
  - precision and recall for refs added, removed, moved and new commits;
  - attribute checks: subject, paths, classes, fast-forward flag;
  - uncertainty flags.

## Harness validation, 2026-12-19, not a counted arm-C run

- **Run:** the *unfrozen* watcher (`watcher.py` sha256 `89df0e5fefcca4f9e600d587eb202335ca18dabab851d0425570d735ccf47a18`) on the snapshot, cold cache.
- **Score:** perfect. 4/4 statuses; 10/10 set items with none extra; 20/20 attributes; uncertainty flags correct. File: `harness-check-score.json`.
- **Cost:** 577.9 s wall, 780.7 s CPU, $0. This cold time comes from serving a 1.4 GB partial repository from a local copy. It is not comparable to the network cold run.
- **Counted runs:** arm C (1 cold, 4 warm) runs only on the frozen `cte-001/watcher-v1`. Arms A and B wait for Leo's go-ahead.
