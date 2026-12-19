# PREREG-001 · A programmable 24-hour continuous broadcast

**Preregistration · Cycle II · MetaSPN goal 1 · registered 2026-12-19**
**Goal owner:** Leo Guinan · **Written up by:** Claude, in the Future Radio studio (2026-12-19T20:55Z)
**Protocol:** [`clm-cc-009`](../CAUSAL_COMPRESSION_AND_TEMPORAL_VELOCITY.md), public goals as preregistered experiments (§10 of the layer-2 note). Velocity is reported as `v = v_move + v_learn` (§7 of that note).
**Ledger:** goal `clm-goal-001` (proposal) · observation hypothesis `clm-goal-002` (hypothesis) · forecast `frc-006` · events `evt-20261219-goal-001` … `003`.

Each item below is tagged with where it came from:
- **[Leo]** is Leo Guinan's own statement (2026-12-19, 15:38 EST).
- **[proposed]** was drafted by the studio and is **not binding until Leo accepts or changes it**. Acceptance is recorded as an event.
- **[open]** is still needed.

This is a public goal and an observational experiment. It is not a promise of an outcome.

---

## 1. The desired future

- **[Leo]** A 24-hour continuous broadcast that is **programmable**, achieved **before January 1** (2027).
- **[Leo]** Preparing a day's run takes **less than one hour, the day before**.
- **[Leo]** The broadcast **includes updates on watched researchers**: what they have applied to their repositories, and how that changes the collective picture of the open problems.
- **[Leo]** The research aim is to **watch convergence and then an explosion into differentiated systems** (§6).

## 2. Acceptance tests (when the goal counts as met)

| # | Test | Source |
| :--- | :--- | :--- |
| A1 | One unbroken 24-hour run: at least 86,400 s of program on the public stream, with total dead air or outage of at most 5 minutes, logged with timestamps | [proposed] thresholds |
| A2 | **Programmable:** the day's program is fully defined by a run-sheet file. Changing only that file changes what airs. Shown with two run sheets that differ | [proposed] definition |
| A3 | **Prep under one hour:** human wall-clock time to prepare the run, from start to approved run sheet, recorded the day before with start and stop timestamps. Leo's approval of the run sheet is inside that hour | [Leo] < 1 h · [proposed] how it is timed |
| A4 | **Watched-researcher updates:** at least one segment built from that day's changes in each watched repository (commits, releases, merged PRs), each item linked to its source commit | [Leo] content · [proposed] form |
| A5 | **Open-problem updates:** a segment showing how those changes moved the ledger's open questions (Q-001 … Q-006): new related claims, relationships, statuses. Each item links to a ledger event | [Leo] content · [proposed] form |
| A6 | **Deadline:** the 24-hour run in A1 ends by 2026-12-31 23:59 EST, so it starts by 2026-12-30 23:59 EST at the latest | [Leo] "before January 1" |

**Studio rules that hold on air:**
- Real people are named as sources only. They are not drawn or voiced.
- Each item says what the repository itself states, with its verification label. Nothing is added about what it means beyond that.
- Nothing airs without Leo's approval of the run sheet.

## 3. Starting position (as of 2026-12-19)

| Item | Status | Source |
| :--- | :--- | :--- |
| 24/7 stream host | Leo's VPS ran a 24/7 X stream loop for more than 24 hours in November 2026. A reset to make the whole box Future Radio's was decided on 2026-11-17. Current state not checked | Leo (studio record, Nov 2026) |
| Digest engine | `python3 -m broadcast.newsroom.cli digest` builds a deterministic daily digest from input deltas (`broadcast/inputs/`) | This repository |
| Episode production | The studio cartoon pipeline renders finished episodes. Today's *The Asymmetry* (6:49) took about 6,000 voice credits and several hours of agent time | Studio production sheet |
| Repository watcher | **Does not exist** | — |
| Run-sheet format and playout from a run sheet | **Do not exist** | — |
| Leo's human time per episode | About **one minute**: long enough to type the idea. The rest of production is machine time | [Leo] 2026-12-19 15:43 EST |
| Machine cost per episode | *The Asymmetry* (6:49): about 6,000 voice credits plus several hours of agent time, about 15 credits per second of program. At that rate a 24-hour day of new episodes would cost roughly 1.3 million credits | Studio production sheet; arithmetic |
| Resource budget (Leo's hours; dollars and credits per day) | **[open]** | — |

### What the experiment therefore measures

Human time per idea is already near its floor, so the **one-hour prep limit (A3) is not the binding constraint**. The binding constraints are on the machine side:
- **Fill:** 86,400 s of program a day, against about one minute of human input per idea.
- **Machine cost** per hour of program: credits, agent time and dollars.
- **Machine latency:** whether a day's run sheet can be rendered and queued between the prep and air time.

**[proposed]** Report alongside `L_t`: credits per program hour, agent hours per program hour, the share of each day that is newly generated versus reused, and Leo's measured prep minutes. Mostly cheap, data-driven segments plus reuse of approved episodes is the expected design. The point is to measure that, not assume it.

## 4. Watch list

**[proposed]** These are already tracked in this corpus. Leo confirms, adds or removes. Public repositories only.

| System | Repository | Baseline already on record |
| :--- | :--- | :--- |
| Emad Mostaque, *A Dot Product Is All You Need* | `emad-ii/dot-product` | main `4ea3faa`; pending branch `dc9015b` (Future Radio Extension 02 baseline, 2026-12-19) |
| P vs NP research watch | `open-goat/pequalnp-proofs` | `clm-tdo-001`, `clm-tdo-002` (dormant since 2026-12-04) |
| MetaSPN Season Zero (this repository) | `MetaSPN/season_zero_kickoff` | merge `d4b03d1` |
| **[open]** Further researchers Leo wants watched | — | — |

Andrew Sutherland's page for Levent Alpöge's further theorems is a web page, not a repository. It can be added as a page watch if Leo wants it.

## 5. Path and distance estimator `L_t`

**[proposed]** Remaining distance is the sum of the studio's hour estimates for milestones not yet passed:
- a milestone counts as passed only when its test passes;
- re-estimates are logged as `v_learn`, never as progress;
- the estimates are studio guesses, not measurements.

| # | Milestone | Test | Est. hours |
| :--- | :--- | :--- | ---: |
| M1 | Watch list confirmed; a watcher writes a daily structured delta per repository (commits, releases, merged PRs, changed files), with hashes | Two consecutive daily deltas for every watched repo | 4 |
| M2 | Mapping: deltas become candidate ledger events (and claim or relationship proposals) in a review queue. Nothing enters the ledger unreviewed | One day's deltas mapped and validated | 6 |
| M3 | Run-sheet format: a JSON file defining the day's segments, order, durations and sources; validator included | A run sheet validates and covers 24 h | 4 |
| M4 | Segment renderers: watched-researcher updates; open-problems board (Q-001 … Q-006); convergence chart (§6); fill and loop programming from existing approved episodes | Each renderer produces a segment from the sample run sheet | 10 |
| M5 | Playout: 24-hour continuous output from a run sheet on the stream host, with auto-restart and an outage log | A 2-hour soak test with a forced restart | 6 |
| M6 | One-command prep the day before, timed | One timed prep under 60 minutes | 3 |
| M7 | Acceptance run: A1–A6 | Goal met | — |
| | | **`L_0`** | **33** |

Reporting: once a day while the goal is open, from 2026-12-20, give `L_t`, `v_move` and `v_learn`, discoveries that changed the path, and failures with their costs.

## 6. What we are watching for: convergence, then differentiation (`clm-goal-002`, hypothesis)

**[Leo]** The aim is to watch the watched systems **converge, then explode into differentiated systems**.

**[proposed] Measurement**, using the ledger's own vocabulary so it is reproducible from this repository:
- **Footprint** `F_i(t)`: the set of open questions, and question-linked claims, that watched system `i`'s updates map to in a rolling 7-day window.
- **Convergence index** `K(t)`: the mean pairwise Jaccard overlap of the footprints `F_i(t)`, together with the share of new relationships between watched systems' claims typed `same_under_assumptions`, `partial_overlap` or `independent_rediscovery`.
- **Differentiation signals:**
  - `K(t)` falls while update volume holds or rises;
  - more relationships typed `specialization`;
  - updates map to questions outside Q-001 … Q-006, which are then registered as new questions.
- **Pattern sought:** `K(t)` rises for at least 7 consecutive days, then falls for at least 7 days with activity at or above baseline.

**Pre-specified limits:**
- This is an observation, not a causal test. A pattern in `K(t)` does not show why it happened.
- With three or four watched systems, `K(t)` is noisy. It is reported with the number of updates behind it.
- The mapping in M2 is a human-reviewed judgment, and the mapper's own frame can create apparent convergence. Disagreements and unmapped updates are reported.
- The pattern is not expected to resolve by January 1. `clm-goal-002` stays open beyond this goal's deadline.

## 7. Forecast

`frc-006`: the goal (A1–A6) is met by 2026-12-31 23:59 EST. Leo has not stated a probability (`stated_probability: null`). The forecast resolves positive, negative or partial at the deadline, with the run log as evidence.

## 8. Open items (`MIS-013`, partly resolved)

To be supplied by Leo:
1. ~~Current hours spent producing Future Radio~~ (supplied: about one minute of human time per episode).
2. Budget: hours, plus dollars and credits per day.
3. Watch-list confirmation and any additions.
4. Acceptance or changes for each **[proposed]** item: thresholds, run-sheet definition, estimator, convergence measure.
