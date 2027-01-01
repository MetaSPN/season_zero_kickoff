# PREREG-001 · A programmable 24-hour continuous broadcast

**Preregistration · Cycle II · MetaSPN goal 1 · registered 2026-12-19**
**Goal owner:** Leo Guinan · **Written up by:** Claude, in the Future Radio studio (2026-12-19T20:55Z)
**Protocol:** [`clm-cc-009`](../CAUSAL_COMPRESSION_AND_TEMPORAL_VELOCITY.md), public goals as preregistered experiments (§10 of the layer-2 note). Velocity is reported as `v = v_move + v_learn` (§7 of that note).
**Ledger:** goal `clm-goal-001` (proposal) · observation hypothesis `clm-goal-002` (hypothesis) · forecast `frc-006` · events `evt-20261219-goal-001` … `003`.

Each item below is tagged with where it came from:
- **[Leo]** is Leo Guinan's own statement (2026-12-19, 15:38 EST).
- **[proposed]** was drafted by the studio and is **not binding until Leo accepts or changes it**. Acceptance is recorded as an event.
- **[open]** is still needed.

**Acceptance (recorded 2026-12-23):** Leo accepted the **[proposed]** items as written: "yes, I accept" (2026-12-22 20:44 ET, R-20261222-002; ledger event `evt-20261222-goal-004`). The tags below are kept as they were, as a record of where each item came from. The **[open]** items stay open, including the daily cap for paid generation, so nothing paid runs.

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
| A1 | A 24-hour run of at least 86,400 s of program on the public stream, logged with timestamps. Reported at one of two levels, never merged: **A1-perfect**, with zero dead air or outage; **A1-allowance**, with total dead air or outage of at most 5 minutes. The goal is met at A1-allowance. Which level was reached is stated | [proposed] thresholds |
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
| 24/7 stream host | **Continuity is already demonstrated in loop form.** The 'Future Radio Warmup' loop has run on X since 2026-11-24 21:11 ET; its elapsed counter read 599:31:22 on 2026-12-19 (an elapsed counter, not verified uptime). It is the do-nothing control (evidence/warmup-loop-*). The goal's new content is therefore programmability, fresh observation and approved programming, not continuity | Leo, 2026-12-19 20:44 EST; platform export |
| Digest engine | `python3 -m broadcast.newsroom.cli digest` builds a deterministic daily digest from input deltas (`broadcast/inputs/`) | This repository |
| Episode production | The studio cartoon pipeline renders finished episodes. Today's *The Asymmetry* (6:49) took about 6,000 voice credits and several hours of agent time | Studio production sheet |
| Repository watcher | **Does not exist** | — |
| Run-sheet format and playout from a run sheet | **Do not exist** | — |
| Leo's human time per episode | About **one minute**: long enough to type the idea. The rest of production is machine time | [Leo] 2026-12-19 15:43 EST |
| Machine cost per episode | *The Asymmetry* (6:49): about 6,000 voice credits plus several hours of agent time, about 15 credits per second of program. At that rate a 24-hour day of new episodes would cost roughly 1.3 million credits | Studio production sheet; arithmetic |
| Resource budget (Leo's hours; dollars and credits per day) | **set 2026-12-27:** $20/day for paid generation on station programming (Leo, R-20261227-001) | — |

### What the experiment therefore measures

Human time per idea is already near its floor, so the **one-hour prep limit (A3) is not the binding constraint**. The binding constraints are on the machine side:
- **Fill:** 86,400 s of program a day, against about one minute of human input per idea.
- **Machine cost** per hour of program: credits, agent time and dollars.
- **Machine latency:** whether a day's run sheet can be rendered and queued between the prep and air time.

**[proposed]** Report alongside `L_t`:
- credits per program hour;
- agent hours per program hour;
- the share of each day that is newly generated versus reused;
- Leo's measured prep minutes;
- **airtime leverage**: program hours per hour of human prep. The target is at least 24×.

Airtime leverage is not evidence of quality or intelligence. It is always reported next to:
- original versus reused content;
- verification work;
- compute spent;
- audience measures, where the platform provides them.

### Framing and design (from an independent review Leo shared, 2026-12-19 about 15:59 EST)

With human input at about one minute per idea, the experiment is not mainly about saving Leo's production time. **[proposed framing]** It tests whether accumulated intelligence can sustain an independently observing broadcast station, *whose daily human maintenance and cost fall as its accumulated history grows*.

**[proposed] Three production tiers:**

| Tier | Content | Production model |
| :--- | :--- | :--- |
| Live observation | Research updates, open problems, convergence charts | Cheap automated segments |
| Discovery | New Future Radio episodes from Leo's ideas | High-capability solvers |
| Accumulated intelligence | Earlier approved episodes and research artifacts | Reusable programming |

**Station hypothesis** (the `clm-cc-005` migration, applied to the station itself): recurring work moves from the discovery tier into the observation and reuse tiers, so cost per program hour falls as history accumulates. It is measured as the daily share of airtime and cost by tier. It is not assumed.

**[proposed] Freshness rule.** Each day, every watched source gets exactly one status:
- **new developments**, with links;
- **verified no change**, checked and nothing new;
- **observation unavailable**, because the check failed.

No-change and unavailable days are aired as what they are. **News is never manufactured to fill airtime.** Fill comes from the reuse tier and is labelled as reuse.

**[proposed] Budget.** First build and measure the **minimum-cost viable station**: the observation and reuse tiers, with no paid generation. Higher daily budgets for the discovery tier then compete against that baseline. **No paid generation runs on the station until Leo approves a daily cap.**

## 4. Watch list

**[proposed]** These are already tracked in this corpus. Leo confirms, adds or removes. Public repositories only.

| System | Repository | Baseline already on record |
| :--- | :--- | :--- |
| Emad Mostaque, *A Dot Product Is All You Need* | `emad-ii/dot-product` | main `4ea3faa`; pending branch `dc9015b` (Future Radio Extension 02 baseline, 2026-12-19) |
| P vs NP research watch | `open-goat/pequalnp-proofs` | `clm-tdo-001`, `clm-tdo-002` (dormant since 2026-12-04) |
| MetaSPN Season Zero (this repository) | `MetaSPN/season_zero_kickoff` | merge `d4b03d1` |
| **[open]** Further researchers Leo wants watched | — | — |

The review recommends keeping these three as the initial sensor network. The watcher is configuration-driven, so adding a researcher means adding a line to `broadcast/watch/watchlist.json`, not writing new code.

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
| M5 | Playout: 24-hour continuous output from a run sheet on the stream host, with auto-restart and an outage log | A 2-hour soak test with a forced restart | ~~6~~ 4 (re-estimated 2026-12-20 as `v_learn` −2 h: continuous output already runs as a loop, so the remaining work is run-sheet switching, auto-restart and the outage log) |
| M6 | One-command prep the day before, timed | One timed prep under 60 minutes | 3 |
| M7 | Acceptance run: A1–A6 | Goal met | — |
| | | **`L_0`** | **33** (re-estimated total for M1–M6: 31) |

Reporting: once a day while the goal is open, from 2026-12-20, give:
- `L_t`, `v_move` and `v_learn`;
- discoveries that changed the path;
- failures, with their costs.

**[proposed] Deadline tracking.** Remaining work (`L_t`, in work hours) and remaining calendar time are tracked separately. Calendar time is measured to the **latest start of the acceptance run**, 2026-12-30 23:59 EST. The 24-hour run itself is critical-path time that no amount of work can compress. Report the **slack** every day: calendar hours to the latest start, minus the hours to finish M1–M6 at the observed work rate.

## 6. What we are watching for: convergence, then differentiation (`clm-goal-002`, hypothesis)

**[Leo]** The aim is to watch the watched systems **converge, then explode into differentiated systems**.

**[proposed] Measurement**, using the ledger's own vocabulary so it is reproducible from this repository:
- **Footprint** `F_i(t)`: the set of open questions, and question-linked claims, that watched system `i`'s updates map to in a rolling 7-day window.
- **Two series, reported separately first:**
  - **footprint overlap** `J(t)`: the mean pairwise Jaccard overlap of the footprints `F_i(t)`;
  - **relationship mix** `Φ(t)`: the share of new relationships between watched systems' claims typed `same_under_assumptions`, `partial_overlap` or `independent_rediscovery`, against `specialization`.
- **Combined index** `K(t)`: defined only once both series have been seen side by side for at least 14 days. The rule for combining them is then registered as a dated amendment, before any pattern in `K(t)` is claimed.
- **Differentiation signals:**
  - `K(t)` falls while update volume holds or rises;
  - more relationships typed `specialization`;
  - updates map to questions outside Q-001 … Q-006, which are then registered as new questions.
- **Pattern sought:** `J(t)` (and, once registered, `K(t)`) rises for at least 7 consecutive days, then falls for at least 7 days with activity at or above baseline.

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
2. ~~Budget: the daily cap for paid generation.~~ (supplied 2026-12-27 16:43 ET, R-20261227-001: **$20 per day** for station programming. Counted in dollars; voice credits are converted at the account's plan rate and logged with each generation. Leo's own episode requests stay authorized by the request itself and are not counted against the cap.) The minimum-cost station needs none.
3. Watch-list confirmation and any additions.
4. Acceptance or changes for each **[proposed]** item: thresholds, run-sheet definition, estimator, convergence measure.
