# CTE-001 harness (zero paid services)

There are two fixtures:
- **calibration** (no `--seed`): fixed, and seen before the freeze;
- **G1** (`--seed`): drawn from the same `CHANGE_CATEGORIES` with the reserved post-freeze seed. See protocol §3a.

```bash
python3 research/cycle-ii/cte-001/build_snapshot.py --mirrors ~/.cache/metaspn-watch --out /tmp/cte001                  # calibration
python3 research/cycle-ii/cte-001/build_snapshot.py --mirrors ~/.cache/metaspn-watch --out /tmp/cte001-g1 --seed <seed_G1>  # unseen G1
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
- **`answer_key.json`** (calibration, schema 0.2, with change flags and the plan) sha256: `6b19a8d89a845704d2ce95df9cdf13f67e0095e1356308f67b72ab4919736960`.
- **`score.py`** grades any arm's per-source observations (the watcher's schema) against the key. It reports:
  - status;
  - precision and recall for refs added, removed, moved and new commits;
  - attribute checks: subject, paths, classes, fast-forward flag;
  - uncertainty flags.

## Harness validation, 2026-12-19, not a counted arm-C run

- **Run:** the *unfrozen* watcher (`watcher.py` sha256 `89df0e5fefcca4f9e600d587eb202335ca18dabab851d0425570d735ccf47a18`) on the snapshot, cold cache.
- **Score:** perfect. 4/4 statuses; 10/10 set items with none extra; 20/20 attributes; uncertainty and change flags correct (re-scored with the final scorer). File: `harness-check-score.json`.
- **Cost:** 577.9 s wall, 780.7 s CPU, $0. This cold time comes from serving a 1.4 GB partial repository from a local copy. It is not comparable to the network cold run.
- **Counted runs:** arm C (1 cold, 4 warm) runs only on the frozen `cte-001/watcher-v1`. Arms A and B wait for Leo's go-ahead.
