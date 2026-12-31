# PREREG-001 · Final outcome report

**Result: not met.** Forecast `frc-006` is resolved **negative**. Ledger event `evt-20261231-goal-006`.

Written at the 2026-12-31 production freeze (16:05 EST, unattended, as the daily scheduled task), for R-20261222-001 task 10. The report is written against A1–A6 **as registered** in [PREREG-001](PREREG-001-CONTINUOUS-BROADCAST.md) and accepted by Leo on 2026-12-22. Nothing here changes a threshold after the fact.

## Why the result is known before the formal deadline

A6 requires the 24-hour run in A1 to end by 2026-12-31 23:59 EST, so it had to start by 2026-12-30 23:59 EST. At this freeze (2026-12-31 16:05 EST) no acceptance run had started:
- no run sheet was signed for 2026-12-29, 12-30 or 12-31 (the last approved prep was for 2026-12-28, `broadcast/prep/2026-12-28/`);
- the M5 soak never ran on the stream host, and no session reached the host (R-20261227-003 task 2, blocked);
- the changeover ceremony was not held (R-20261222-002 task 5);
- no message from Leo has reached the queue since 2026-12-27 17:15 EST, and the 2026-12-30 runbook said that without a reply this freeze would treat it as "let it miss".

A run that starts later than 2026-12-30 23:59 EST cannot end by the deadline. **Limit of this evidence:** it is the absence of any run log, request or prep record in this repository and the claude.ai Project. If Leo holds a timestamped log of a 24-hour public run that started by 2026-12-30 23:59 EST, this resolution is wrong and is corrected as `subsequent_correction`.

## Acceptance tests

| # | Test (as registered) | Result | Evidence |
| :-- | :-- | :-- | :-- |
| A1 | A 24-hour run, ≥ 86,400 s of program on the public stream, timestamped; reported as A1-perfect or A1-allowance | **Not met.** No acceptance run took place, so neither level was reached | No run log exists. The warmup loop (control L) is not a programmed run |
| A2 | Programmable: changing only the run-sheet file changes what airs, shown with two run sheets | **Not met as registered** (nothing aired). Partial evidence off air only: two differing run sheets validate (`broadcast/runsheet/samples/sample-a.json`, `sample-b.json`) and the playout code follows a run sheet in local tests | `broadcast/tests/`; R-20261222-001 task 3 (blocked: host) |
| A3 | Prep under one hour, timed start to approved run sheet, the day before | **Met** on 2 of 3 timed preps: 1.5 min (for 12-26: 18:15:30 → 18:17:02 EST, 2026-12-25) and 28.2 min (for 12-28, approved 17:11 EST, 2026-12-27). The first prep (for 12-25) took 988.3 min wall clock, overnight, and is reported, not dropped | `broadcast/prep/2026-12-25/`, `2026-12-26/`, `2026-12-28/` `prep.json` |
| A4 | Watched-researcher updates: a segment from each repository's changes that day, linked to commits | **Not met as registered** (no broadcast day). The renderer exists and built the updates segment on three prep days, every source labelled changed, unchanged or unknown | `broadcast/render/`; `broadcast/prep/*/updates-*.mp4` |
| A5 | Open-problem updates: a segment showing how changes moved Q-001 … Q-006, items linked to ledger events | **Not met as registered** (no broadcast day). The open-problems board renders on the same three prep days | `broadcast/prep/*/board-*.mp4` |
| A6 | The A1 run ends by 2026-12-31 23:59 EST (starts by 2026-12-30 23:59 EST) | **Not met.** No start by the latest start | This report, §1 |

`frc-006` asked whether A1–A6 are all met. A1 and A6 are not, so the forecast resolves **negative**, not partial.

## Path: what was built and what was not

`L_0` = 33 h, re-estimated to 31 h on 2026-12-20 (`v_learn` −2 h: continuous output already ran as the loop). Final `L_t` = **4 h**, unchanged since 2026-12-25 18:17 EST.

| Milestone | Test passed | Hours |
| :-- | :-- | --: |
| M1 watcher | 2026-12-20 (first qualifying run `20261220T210539Z`) | 4 |
| M3 run-sheet format | 2026-12-23 | 4 |
| M2 mapping | 2026-12-24 | 6 |
| M4 segment renderers | 2026-12-25 freeze (built 12-24) | 10 |
| M6 timed prep | 2026-12-25 18:17 EST | 3 |
| M5 playout on the host (2-hour soak, forced restart) | **never**: code built and tested locally | 4 left |
| M7 acceptance run | **never** | — |

`v_move` totalled 27 h in six days (12-20 to 12-25). From 2026-12-26 to the deadline it was 0: every remaining step needed the stream host or Leo, and neither reached the queue.

## Why it was not met (what the log shows, not a causal claim)

1. **The binding constraint was access, not work.** From 2026-12-25 the remaining work was estimated at 4 h, all on the host, against 127.8 h of calendar slack on 12-24. The slack ran out without the host ever being reached.
2. **The daily freeze runs in the cloud with no link to Leo's Mac**, and the stream host is reachable only through it (R-20261227-003). No session on the Mac took the handoff (`production/handoff-stream-host-2026-12-27.md` in the Project).
3. **Steps only Leo could take did not happen:** the second private X source's RTMP URL and key, the warmup loop's final totals, a "start prep" for 12-29 or later, and the ceremony. The window rule moved each to blocked after two misses and put it to him as a decision.
4. The station's own work never stopped: 12 freezes ran, the watcher observed every source every day (13 runs, 5/5 complete each day), and the runbook went out daily.

## What carries on

- `clm-goal-002` (convergence then differentiation) stays open, as PREREG-001 §6 said it would. `J(t)` and `Φ(t)` are still unreported: the mapped candidates since 12-28 await review.
- The audience comparison (PREREG-001-AUDIENCE-COMPARISON.md) has **no treatment days**: no programmed day aired. Control L keeps running until Leo ends it.
- R-20261222-001 asked that TRC-PILOT-001 P1 stay outside the registered experiment until PREREG-001's result was recorded. **It is now recorded.**
- Any later 24-hour run is outside PREREG-001 as registered. If Leo wants one, it is a new goal or a dated amendment registered before it starts, never a re-scoring of this one.

## Costs (whole goal, 2026-12-19 to this freeze)

| Item | Total |
| :-- | :-- |
| Watcher | 13 runs: 4,105.7 s wall, 6,603.9 s CPU, $0 |
| Station-programming paid generation | $0 (cap $20/day from 2026-12-27; never used) |
| Voice credits, station era (all studio episodes on Leo's own requests, as their sheets report) | 183,589 (≈ $22) |
| Leo's measured prep | 988.3 + 1.5 + 28.2 min over three preps |
| Agent tokens | not observable (`null`) |
