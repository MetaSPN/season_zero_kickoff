# PREREG-001 progress log

Reported per the preregistration:
- `L_t` in studio-estimated work hours. A milestone counts only when its test passes.
- `v_move` (progress) and `v_learn` (re-estimation).
- **Slack:** calendar hours to the latest start of the acceptance run (2026-12-30 23:59 EST), minus the hours of work remaining.
- Discoveries, and failures with their costs.

## 2026-12-19 (day 0, partial)

- **M1 (watcher)** is built: configuration-driven, git-only, 11/11 tests passing. The first real observation set **baselines** for all three proposed sources, with hashed deltas under `broadcast/watch/deltas/2026-12-19/`:
  - `emad-ii/dot-product`: main `4ea3faa`, 8 refs, pending branch `dc9015b` still present. This matches the Extension 02 baseline.
  - `open-goat/pequalnp-proofs`: main `4db4bf9`, 46 refs.
  - `MetaSPN/season_zero_kickoff`: main `d4b03d1`.
- **M1's test is not yet passed.** It needs two consecutive daily deltas, so the earliest it can pass is 2026-12-20.
- `L_t` = 33 h (unchanged from `L_0`). `v_move` = 0, `v_learn` = 0.
- **Slack** at 2026-12-19 16:00 EST: about 272 calendar hours to the latest start, minus 33 work hours.
- **Discovery that changed the path:** in the studio sandbox the GitHub API was blocked by a network proxy, but public git was not. The watcher therefore uses git only, with no tokens and no API rate limits.
- **Cost:** no paid generation. About 4 minutes of machine time for the first fetch.
