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

### 2026-12-19, later (review fixes and the first CTE-001 measurements)

An independent review of PR #4, shared by Leo, found four problems. All four are fixed and tested (14/14 tests pass):
1. **Same-day reruns overwrote that day's delta and could erase a recorded change.** Observations are now immutable per run, and the daily view is derived from all runs of the date.
2. **A failure after the fetch could crash the whole watcher.** Failures are now isolated per source at every stage.
3. **The observation boundary was not declared.** It is now stated in every observation: git refs and commits only; no releases beyond their tags, no pull requests, issues or CI.
4. **The watcher's own commits counted as research.** They are now classed as instrumentation by path and never counted as research. Without this, the station could observe itself into apparent convergence.

The day-0 files were moved into the new layout unchanged. Their receipt is **backfilled** from that run's shell timing and marked as such.

**CTE-001, the first capability-economics data** (repository observation compiled into a deterministic solver):

| Run | Cache | Wall s | CPU s | Storage | USD | Human min |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `20261219T210154Z` (v0, backfilled) | cold | 251.9 | 470.1 | about 1.50 GB | 0 | not recorded |
| `20261219T212520Z` | warm | 3.9 | 0.8 | about 1.50 GB | 0 | not recorded |

The warm cache cut wall time about 65-fold for this repo set. That is one pair of runs, not a measured distribution.

**Instrumentation gap found by the second run:**
- Run `20261219T212520Z` classed the watcher's own commit on `goal/m1-repo-watcher` as **mixed**, so it counted as a research development for `season-zero-kickoff`. The cause: `broadcast/tests/test_watch.py` was not listed in the instrumentation paths.
- That run is kept as recorded. The config now lists the test file, and the change shows in the next receipt's watchlist hash.
- This is a `v_learn` item, not a change in progress.

`L_t` is still 33 h. M1's test still needs an observation on 2026-12-20.

### 2026-12-19, later still (second review: concurrency, timing coverage, truncation, acquisition)

**Fixed and tested** (16/16 tests pass):
- a single-writer lock and atomic writes;
- timing now covers the daily-view derivation;
- capped commit ranges are classed `uncertain` and counted as research, never assumed to be instrumentation.

**First acquisition receipt** (`broadcast/watch/acquisition/M1-repo-watcher.v1.json`, status **open**):
- **Agent work windows:** about 14.7 minutes of wall-clock time, from message and commit timestamps. That is an upper bound that includes tool latency. The cold first run is booked as operating cost, not acquisition.
- **Artifact:** 609 lines including the README; 16 tests.
- **Corrections from review:** 7, plus 1 config gap found by a live run.
- **Paid services:** $0.
- **Not recorded:** agent tokens (not visible from inside the session), the two outside reviews' costs, and Leo's reading time.
- **Not started:** integration on the stream host.
- **Break-even:** not yet computable. It needs acquisition in dollars or tokens, and the cost of the process the watcher replaces (an agent checking three repositories by hand each day), which has not been measured.

### 2026-12-19, 16:40 EST: CTE-001 registered

The comparison protocol was registered **before any comparison run**: [CTE-001](CTE-001-REPOSITORY-OBSERVATION.md).
- **Arms:** A, a general agent; B, an agent with git and the previous observation (the primary comparison); C, the frozen watcher.
- **Test data:** a planted-change snapshot whose answer key is known by construction.
- **Measures:** each resource in its own unit, with unknowns kept as unknown.
- **Freeze:** the watcher is frozen as `cte-001/watcher-v1` when M1 passes.
- **Next build step:** M2 begins after the freeze.
- **Not yet authorized:** arms A and B, which use agent runs, wait for Leo's go-ahead.

### 2026-12-19, 17:40 EST: CTE-001 harness built and validated (no paid services)

- **Snapshot and independent answer key:** `research/cycle-ii/cte-001/`. Build time 22 s.
- **Harness check:** the unfrozen watcher scored perfectly against the key (4/4 statuses, 10/10 items, 20/20 attributes). This validates the harness only. It is **not** a counted arm-C result.
- **Cold run in the harness:** 578 s. Serving the 1.4 GB partial pequalnp copy from a local remote is slow.
- **Protocol additions:** reporting rules (cold and warm reported separately; five runs show preliminary variance, not tails; every arm graded on the independent key), arm D in the arm table, and the scaling plan.
- **Unchanged:** `L_t` stays at 33 h.

### 2026-12-19, about 18:15 EST: calibration and generalization separated

- **Protocol §3a:** the calibration fixture (seen before the freeze) establishes correctness only. An **unseen fixture G1** comes from the same predeclared change categories, with seed `sha256("CTE-001-G1:" + frozen commit + ":" + M1-passing receipt)`. That seed cannot be known before the freeze.
- **Fixed now:** the generator, scorer and calibration-key hashes.
- **Generator checks on test seeds** fixed two generator bugs: annotated tags used as branch bases, and empty plans.
- **Protocol §3b:** computational compression (arms A–C) and causal compression (arm D) are named separately.
- **Unchanged:** `L_t` stays at 33 h.

### 2026-12-19, about 18:25 EST: seed commitments

The G1 seed is verifiable but operator-influenced. The protocol now commits to four rules:
1. Use the first qualifying receipt.
2. Never regenerate the seed.
3. Preserve every run and receipt, so the hash chain exposes any grinding.
4. Report G1 whatever the result.

A public randomness beacon is noted for higher-stakes experiments. G1's scope is stated: generalization within the declared generator, not arbitrary real-world behaviour.

### 2026-12-19, 20:45 EST: request queue and daily freeze

At Leo's direction (20:37 EST), his requests are now **queued** and run together at the daily **production freeze**. The freeze ends in a **daily runbook** that Leo approves (`broadcast/queue/README.md`, `broadcast/runbook/TEMPLATE.md`).
- **Queued:** `R-20261219-001` (the openai/math drop; analysis done; baseline, watch-list addition after the freeze, and Extension 04 queued) and `R-20261219-002` (the queue itself; the first runbook is due at the 2026-12-20 freeze).
- This adds a run-sheet precursor to M3 and the prep workflow M6. `L_t` is unchanged until those milestones' tests pass.

### 2026-12-20, day 1 (first production freeze, 16:05 EST; unattended)

**Distance.** `L_t` = 33 − 4 (M1 passed) − 2 (M5 re-estimate) = **27 h**.
- `v_move` = **4 h**. M1 passed: two consecutive daily observations of every watched source, none unavailable. First qualifying run: `20261220T210539Z`.
- `v_learn` = **−2 h**. M5 shrinks from 6 to 4 h because continuous output already runs as the warmup loop. This is re-estimation, not progress.

**Calendar.** 247.6 h to the latest start (2026-12-30 23:59 EST), measured at 16:24 EST. **Slack ≈ 220 h** if the remaining 27 estimated work hours were done back to back. The binding constraint is not work hours. It is the open decisions in the runbook (cap, approvals, studio commit), which gate M4's programming and any recurring freeze.

**Freeze.**
- `cte-001/watcher-v1` → `01496f3e5c8693d14f0210c8293cb56416f507d3`.
- `watcher_version_sha256` = `89df0e5fefcca4f9e600d587eb202335ca18dabab851d0425570d735ccf47a18`.
- `seed_G1` = `8b8f526bdcb39b33fa766b1957805bcdfd2e1d05190f412cf356c89a48be7622`, computed once.
- The tag exists in the studio workspace, but its push was refused (HTTP 403 from the session proxy). Pushing it is pending with Leo. The seed does not depend on the tag.

**Per-source developments (2026-12-20).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes: `goal/request-queue` branch added (10 research and 5 mixed commits); main unchanged | yes: `goal/m1-repo-watcher` moved by 6 instrumentation or mixed commits |
| openai-math | baseline only (added after the freeze) | — |
| three-constants | baseline only (added after the freeze) | — |

All research activity observed on the original list today is the station's own. Convergence series J(t) and Φ(t) are not meaningful with one active source, so none are reported.

**Watch list.** Grew from 3 to 5 sources after the freeze: openai-math (R-20261219-001) and three-constants (R-20261220-001, approved by Leo at 11:02 EST).

**Queue.** Processed in one batch: R-20261219-001…004 and R-20261220-001. Two extension episodes were exported for approval. The audience comparison was preregistered (`PREREG-001-AUDIENCE-COMPARISON.md`). The reuse catalog totals 39.2 approved minutes. Runbook: `broadcast/runbook/2026-12-21.md`.

**Failures.**
1. The `cte-001/watcher-v1` tag push was refused twice: by git, with "unexpected disconnect", and by the GitHub API, with 403. This is a policy refusal, so it was not retried further.
2. In Extension 04, one line's audio split misassigned a sentence (L009/L011). The gate caught it, and it was re-cut by silence at no credit cost.

**Receipt costs.**
- Watcher: 2 runs, 10.7 s wall, 3.9 s CPU, $0.
- Generation: 8,318 voice credits for two episodes.
- Leo: 0 minutes during the freeze.
- Agent time: about 75 min.
- Tokens: not observable (null).

### 2026-12-21, day 2 (production freeze, 16:05 EST; unattended, as the daily scheduled task)

**Distance.** `L_t` = **27 h**, unchanged.
- `v_move` = **0 h**. No milestone test passed today. M2–M6 are not started; no queued request asks for M2 code.
- `v_learn` = **0 h**. No re-estimates.

**Calendar.** 223.7 h to the latest start (2026-12-30 23:59 EST), measured at 16:16 EST. **Slack ≈ 197 h** if the remaining 27 estimated work hours were done back to back. The binding constraint is still not work hours. It is the open decisions (the daily cap, the go-ahead for CTE-001 arms A and B) and the absence of any queued request to build M2–M6.

**Observation.** One run, `20261221T210552Z`, completeness 5/5, none unavailable. Receipt sha256 `26f187017920912367e6077e277bfcbd2492ace00164e2d272d3b3639c8f5ebf`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-21).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes: `goal/request-queue` fast-forwarded `01496f3` → `156967c`, 5 commits (2 research, 3 mixed); main unchanged at `d4b03d1` | yes: the 3 mixed commits |
| openai-math | none (first delta after baseline: empty) | none |
| three-constants | none (first delta after baseline: empty) | none |

All research activity observed today is again the station's own. J(t) and Φ(t) are not reported (one active source; M2 mapping not built).

**Freeze-day checks.**
- CTE-001 §4: the freeze record stands. `cte-001/watcher-v1` is still absent from GitHub (`git ls-remote`, 16:16 EST). The tag push is still pending with Leo.
- Audience comparison, rule 4: no daily snapshot of the loop's lifetime totals exists for 2026-12-20 or 2026-12-21, because the freeze has no access to the streaming platform. It has gone to Leo as a decision. Until snapshots exist, the control stays the labelled lifetime average.
- No CTE-001 arm was run.

**Queue.** R-20261221-001 done: Episode 02 v3 (L040 retake: the ledger is now merged, PR #1 `d4b03d1`) was exported and sent for approval, and studio commit `10430d0` landed on `gods-vs-monsters`. R-20261219-002 is recurring. R-20261219-003 is still blocked. Nothing is carried to the next freeze. Runbook: `broadcast/runbook/2026-12-22.md`. Approved airtime is 54.5 min (Ext02/04/05 approved by Leo at 08:53 EST).

**Failures.**
1. Cold-cache cost: the watcher took 529.7 s wall in a fresh session, against 4–6 s warm yesterday. This is expected from the protocol's cold/warm split, not a fault. But each scheduled freeze starts cold, so the daily cost is now about 9 min of machine time and 1.2 GB of transfer.
2. The gate's transcriber (faster-whisper small.en) and `num2words` were missing from the fresh session and had to be installed. The model download was not throttled.
3. The loop-snapshot rule has gone unmet for two days (see the freeze-day checks).

**Receipt costs.**
- Watcher: 1 run, 529.7 s wall, 612.8 s CPU, 1.219 GB storage, $0.
- Generation: 139 voice credits (one line; ElevenLabs lists $0.0167).
- Studio machine time: 46 s build, 391 s export.
- Leo: 0 minutes during the freeze.
- Agent time: about 30 min.
- Tokens: not observable (null).

### 2026-12-22, day 3 (production freeze, 16:05 EST; unattended, as the daily scheduled task)

**Distance.** `L_t` = **27 h**, unchanged.
- `v_move` = **0 h**. No milestone test passed today. M2–M6 are not started; no queued request asks for M2 code.
- `v_learn` = **0 h**. No re-estimates.

**Calendar.** 199.7 h to the latest start (2026-12-30 23:59 EST), measured at 16:15 EST. **Slack ≈ 173 h** if the remaining 27 estimated work hours were done back to back. Slack fell 24 h in a day with no work done, as it will every day until M2–M6 have a request behind them. The binding constraint is still the open decisions and the absence of any queued build request, not work hours. This now goes to Leo as runbook decision 6.

**Observation.** One run, `20261222T210610Z`, completeness 5/5, none unavailable. Receipt sha256 `567b3401d45e1aac2d3a81ed23dffc5b24486f1098c10dea0ce1502d87348c95`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-22).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes: `goal/request-queue` fast-forwarded `156967c` → `798d82e`, 1 mixed commit (the 2026-12-21 freeze); main unchanged at `d4b03d1` | yes: the same mixed commit |
| openai-math | none | none |
| three-constants | none | none |

All research activity observed today is again the station's own. J(t) and Φ(t) are not reported (one active source; M2 mapping not built).

**Freeze-day checks.**
- CTE-001 §4: the freeze record stands. `cte-001/watcher-v1` is still absent from GitHub (`git ls-remote`, 16:10 EST). The tag push is still pending with Leo.
- Audience comparison, rule 4: no daily loop snapshot for 2026-12-22 either (three days unmet). It stays with Leo as a decision; the control stays the labelled lifetime average.
- No CTE-001 arm was run.

**Queue.** No new request since the last freeze. R-20261219-002 (recurring) ran; R-20261219-003 is still blocked. Nothing carried to the next freeze. No studio work, no generation. Runbook: `broadcast/runbook/2026-12-23.md`. Approved airtime is unchanged at 54.5 min; Episode 02 v3 still awaits approval.

**Failures.**
1. The loop-snapshot rule has now gone unmet for three days (see the freeze-day checks).
2. No other failures. The cold watcher run took 379.5 s wall, against 529.7 s yesterday; both are cold-clone runs, so the difference is network, not the watcher.

**Receipt costs.**
- Watcher: 1 run, 379.5 s wall, 710.7 s CPU, 1.505 GB storage, $0.
- Generation: 0 voice credits.
- Studio machine time: none.
- Leo: 0 minutes during the freeze.
- Agent time: about 15 min.
- Tokens: not observable (null).
