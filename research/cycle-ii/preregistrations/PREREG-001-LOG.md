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

### 2026-12-23, day 4 (production freeze, 16:05 EST; unattended, as the daily scheduled task)

**Distance.** `L_t` = **23 h** (was 27 h).
- `v_move` = **4 h**: M3's test passed (a run sheet validates and covers 24 h: `broadcast/runsheet/samples/sample-a.json` and `sample-b.json`, `broadcast/tests/test_runsheet.py`).
- `v_learn` = **0 h**. No re-estimates. M5's code was built ahead of its due date, but its test (the 2-hour soak on the stream host with a forced restart) has not run. It stays at 4 h in `L_t` until the soak passes.
- Acceptance: Leo accepted the **[proposed]** items ("yes, I accept", 2026-12-22 20:44 ET; `evt-20261222-goal-004`). The thresholds and the estimator used in this log are now accepted, not proposed.

**Calendar.** 175.7 h to the latest start (2026-12-30 23:59 EST), measured at 16:17 EST. **Slack ≈ 153 h** if the remaining 23 estimated work hours were done back to back. The observed work rate is the binding constraint: one freeze a day. About 19 h of build (M2, M4, M6) plus the M5 soak remain before the 2026-12-29 go/no-go, which is five freezes. This has gone to Leo as runbook decision 4. The acceptance run's own 24 h is critical-path time on top of that.

**Observation.** One run, `20261223T210617Z`, completeness 5/5, none unavailable. Receipt sha256 `b34168136792f88adaa747a5298acf5bb6f0e8652bb636bb4da6b59d4b863275`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-23).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes: `goal/request-queue` fast-forwarded `798d82e` → `87b0feb`, 3 commits (2 research: Leo's requests R-20261222-001 and -002, queued; 1 mixed: the 2026-12-22 freeze); main unchanged at `d4b03d1` | yes: the mixed commit |
| openai-math | none | none |
| three-constants | none | none |

All research activity observed today is again the station's own, including Leo's requests to it. J(t) and Φ(t) are not reported: one active source, and M2 mapping is not built. Today's freeze commit adds `broadcast/runsheet/` and `broadcast/playout/`, which are outside the watchlist's instrumentation paths. Tomorrow's watcher will therefore count that commit as research (mixed). The watchlist is part of the frozen CTE-001 inputs and was not changed.

**Freeze-day checks.**
- CTE-001 §4: the freeze record stands. `cte-001/watcher-v1` is still absent from GitHub (`git ls-remote`, 16:06 EST). The tag push is still pending with Leo.
- Audience comparison: Amendment 1 recorded (`evt-20261222-goal-005`). Control L ends at the changeover ceremony. Rule 4's daily snapshots for 20–22 Dec were not taken, and the control is reported as an interval average, from the 2026-12-19 export to Leo's final totals.
- No CTE-001 arm was run. No paid generation ran.

**Queue.** Two requests were picked up.
- R-20261222-001: the host-needs list was sent to Leo; M3 done; M5's first build landed (soak pending); the rest are queued with registered due dates.
- R-20261222-002: acceptance and control decision recorded; the ceremony tasks are queued.

R-20261219-002 is recurring; R-20261219-003 is still blocked. The queue tool now records a `due` time per task, plus `missed_due`. Runbook: `broadcast/runbook/2026-12-24.md`.

**Failures.**
1. The run-sheet validator found that Episode 02 v2, the posted and approved cut, has no full sha256 on record (only `f9429de4…f9a830`). It can't go on any run sheet until Leo approves v3 or supplies v2's digest. This is a record-keeping gap from 2026-12-19, found today.
2. The approved assets' digests were copied from the production sheets and request notes. They were not re-hashed against the MP4 files, which are not in this session. The playout hashes the files on the host before sending, so a wrong digest there would stop the run rather than air the wrong file.
3. The cold watcher run took 466.7 s wall (379.5 s yesterday, 529.7 s the day before). This is network variance on cold clones, not a fault.

**Receipt costs.**
- Watcher: 1 run, 466.7 s wall, 722.3 s CPU, 1.219 GB storage, $0.
- Generation: 0 voice credits.
- Build and test: suite 41 s; playout tests (ffmpeg) about 80 s.
- Leo: 0 minutes during the freeze.
- Agent time: about 25 min.
- Tokens: not observable (null).

### 2026-12-24, day 5 (production freeze, 16:05 EST; unattended, as the daily scheduled task)

**Distance.** `L_t` = **17 h** (was 23 h).
- `v_move` = **6 h**: M2's test passed (one day's deltas mapped and validated). `broadcast/mapping/` maps the watcher's daily deltas into candidate ledger events in a review queue; 2026-12-23 and 2026-12-24 were mapped and both validate against the event and claim schemas and the ledger validator (`broadcast/tests/test_mapping.py`, 8 tests). Nothing entered the ledger: all 10 candidates are pending Leo's review, and the question links in `broadcast/mapping/sources.json` are proposed.
- `v_learn` = **0 h**. No re-estimates.
- Remaining: M4 10 h, M5 4 h (soak only; code built), M6 3 h.

**Calendar.** 151.7 h to the latest start (2026-12-30 23:59 EST), measured at 16:14 EST. **Slack ≈ 134.7 h** if the remaining 17 estimated work hours were done back to back. The binding constraints are host access (the M5 soak, due at the next freeze) and the work rate: about 13 h of build (M4, M6) before the 2026-12-29 go/no-go, which is four freezes. Both are runbook decisions (3 and 5).

**Observation.** One run, `20261224T210659Z`, completeness 5/5, none unavailable. Receipt sha256 `15d41a958f0feda66938ec8ab6c38e287ed6171db44c7b1fa13be4fe6bee4da5`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-24).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes: `goal/request-queue` fast-forwarded `87b0feb` → `95a3712`, 1 commit (mixed: the 2026-12-23 freeze, which added `broadcast/runsheet/` and `broadcast/playout/` outside the instrumentation paths, as yesterday's log predicted); main unchanged at `d4b03d1` | yes: the same mixed commit |
| openai-math | none | none |
| three-constants | none | none |

The only research activity observed is again the station's own, and today it is only its own freeze commit. The M2 mapping records it as self-observation with no question links. J(t) and Φ(t) are not reported: one active source, and no mapped candidate has been reviewed.

**Freeze-day checks.**
- CTE-001 §4: the freeze record stands. `cte-001/watcher-v1` is still absent from GitHub (`git ls-remote`, 16:12 EST). The tag push is still pending with Leo.
- Audience comparison: no rule falls due today under Amendment 1.
- No CTE-001 arm was run. No paid generation ran.

**Queue.** No new request. R-20261222-001: M2 done (test passed, 2 days early); the M5 soak, A2 on the host and per-stream logging stay due at the 2026-12-25 freeze and need host access. R-20261222-002 unchanged. R-20261219-002 is recurring; R-20261219-003 is still blocked. Runbook: `broadcast/runbook/2026-12-25.md`.

**Failures.**
1. None in the run. Host access has not arrived, so three tasks due at the next freeze are at risk of their first miss.
2. The watcher's daily view keeps only ref-level events for non-default branches, so the mapper describes this repository's activity by ref movement and class counts, not by commit subject. This is a property of the frozen watcher, recorded here rather than changed.

**Receipt costs.**
- Watcher: 1 run, 320.2 s wall, 603.8 s CPU, 1.219 GB storage, $0.
- Generation: 0 voice credits.
- Build and test: full suite 42.0 s (36 tests); mapping 2 days, under 1 s.
- Leo: 0 minutes during the freeze.
- Agent time: about 25 min.
- Tokens: not observable (null).

### 2026-12-25, day 6 (production freeze, 16:05 EST; unattended, as the daily scheduled task)

**Distance.** `L_t` = **7 h** (was 17 h at the last log entry).
- `v_move` = **10 h**: M4's test passed in the 2026-12-24 build session (R-20261224-001): `broadcast/render/` renders the updates segment, the open-problems board and the convergence chart as deterministic MP4s with manifests. This is the first log entry since that session, so it is counted here.
- `v_learn` = **0 h**. No re-estimates.
- Remaining: M5 4 h (soak on the host only; code built), M6 3 h (tool built; its test, one timed prep under 60 min, is not met: the first attempt took 988.3 min because the clock ran overnight between Leo's two messages). A3's definition was not changed.

**Calendar.** 127.8 h to the latest start (2026-12-30 23:59 EST), measured at 16:13 EST. **Slack ≈ 120.8 h** if the remaining 7 estimated work hours were done back to back. Work hours are no longer the constraint. The binding constraints are now two inputs from Leo: host access with a second private X source (the M5 soak, A2 and per-stream logging all missed their 12-25 due time today, first miss), and one prep he can start and finish in a sitting (M6). Both are runbook decisions (1 and 3). The acceptance run's own 24 h is critical-path time on top.

**Observation.** One run, `20261225T210633Z`, completeness 5/5, none unavailable. Receipt payload sha256 `9914cdd3ef97ebca2f664596409f91b2697b5380ce09e3d229445d32416e9892`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-25).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes: `goal/request-queue` fast-forwarded `95a3712` → `61faf6c`, 9 commits (8 research: R-20261224-001's work, the M4/M6 build, CTE-001 first runs and write-up, the 12-25 prep and its approval, the sequential arm-C runs, a queue note correction; 1 mixed: the 2026-12-24 freeze); main unchanged at `d4b03d1` | yes: the mixed commit |
| openai-math | none | none |
| three-constants | none | none |

The only research activity observed is again the station's own. M2 mapped the day: 5 candidates (1 changed, self-observation with no question links; 4 unchanged; 0 unknown), all valid and pending Leo's review. J(t) and Φ(t) are not reported: one active source, and today's candidates are unreviewed.

**Freeze-day checks.**
- CTE-001 §4: the freeze record stands. `cte-001/watcher-v1` is still absent from GitHub (`git ls-remote`, 16:07 EST). The tag push stays with Leo.
- CTE-001: arms A, B and C ran on 12-24 (Leo's go-ahead, R-20261224-001), and arm C was re-run sequentially on 12-25 (R-20261225-001). No arm was run at this freeze.
- PREREG-001 window rule: the three host tasks due at this freeze missed for the first time and were re-dated to the 2026-12-26 freeze; the miss is kept in `missed_due`.
- Audience comparison: no rule falls due today under Amendment 1. No paid generation ran.

**Queue.** R-20261225-001 closed done. R-20261224-001 closed as blocked on its one open task (the tag push). R-20261222-001 and -002: host tasks re-dated (first miss). R-20261219-002 recurring; R-20261219-003 still blocked. Runbook: `broadcast/runbook/2026-12-26.md`.

**Failures.**
1. Three tasks missed their due time (M5 soak, A2 on the host, per-stream logging): no host access. A second miss at the next freeze makes them blocked.
2. M6's first timed prep did not meet A3 (988.3 min against 60). Recorded as not met, not redefined.
3. Two tests failed at the start of this freeze (`test_prep.py::test_timed_prep_start_to_approval`, `test_render.py::test_program_renders_every_segment_and_fills_the_day`). Cause: they copied the live catalog, and since Leo approved the 12-24 rendered segments at 10:28 ET, a fresh render of 12-24 was already approved, so the "not yet approved" assertions failed. The code was right; the tests were not hermetic. Fixed in the tests only: their fixtures now drop observation-tier entries from the copied catalog. Full suite after the fix: 43 passed (94.5 s).
4. Arm C lost pequalnp-proofs to the 900 s fetch timeout in all 10 concurrent runs on 12-24 and in 2 of 5 sequential G1 runs on 12-25. Recorded in the CTE-001 results; the watcher was not changed.

**Receipt costs.**
- Watcher: 1 run, 331.9 s wall, 538.3 s CPU, 1.219 GB storage, $0.
- Mapping: 1 day, under 1 s.
- Build and test: full suite 94.5 s (43 tests), run twice.
- Generation: 0 voice credits.
- Leo: 0 minutes during the freeze; the 12-25 prep clock read 988.3 min.
- Agent time: about 20 min.
- Tokens: not observable (null) for this freeze; CTE-001 runs on 12-24 reported about 1.4 M in total.

### 2026-12-25, 18:17 EST: M6 passed

**Distance.** `L_t` = **4 h** (was 7 h). `v_move` = **3 h**: M6's test passed. Prep for 2026-12-26 started 18:15:30 EST on Leo's "start prep" and was approved 18:17:02 EST on his "approve": **1.5 min, under A3's 60**. Both times are when the session received his messages, so the true interval may differ by seconds. `v_learn` = 0. The first attempt (988.3 min) stays on record. Remaining: M5's 2-hour soak on the host. Slack ≈ 125.7 − 4 ≈ 121.7 h (125.7 h to the latest start at 18:17 EST).

**What happened in the prep.** The first render's updates segment showed all five sources as unknown, because the renderer shows only reviewed ledger events and 12-25's candidates were unreviewed. Leo chose "accept all, re-render": the 5 candidates were accepted in his name and promoted, the 3 stale awaiting-approval entries from the first render were removed from the catalog, and the block was re-rendered with the same start time. Both starts are in `broadcast/prep/2026-12-26/prep.json`. Sheet `RS-20261226-A` validates with approval required.

**Receipt costs.** $0; 0 credits; two renders, a few seconds of machine time each; Leo 1.5 min on the clock.

### 2026-12-26, day 7 (production freeze, 16:05 EST; unattended, as the daily scheduled task)

**Distance.** `L_t` = **4 h** (unchanged since the 12-25 18:17 entry).
- `v_move` = **0 h**. No milestone test passed since the last entry.
- `v_learn` = **0 h**. No re-estimates.
- Remaining: M5 4 h, all of it the 2-hour soak on the host with a forced restart (code built and tested locally). A2 on the host and per-stream logging ride with it.

**Calendar.** 103.7 h to the latest start (2026-12-30 23:59 EST), measured at 16:18 EST. **Slack ≈ 99.7 h** if the remaining 4 estimated work hours were done back to back. Work hours are not the constraint. The binding constraint is one input from Leo: host access with a second private X source. Under the window rule the three host tasks are now **blocked** (second miss), so they leave the freeze's carry list and sit with Leo as runbook decision 1. The go/no-go on 2026-12-29 needs the soak, the second-source check (due 12-28) and the outside observer; if the host is not available by about the evening of 12-28, the ceremony moves. The acceptance run's own 24 h is critical-path time on top.

**Observation.** One run, `20261226T211001Z`, completeness 5/5, none unavailable. Receipt sha256 `81b9bf83a7d8784d71c101f47077fe56a91bacb5f3b1d37c8d27644957d65c83`; daily view payload sha256 `8e2b6d9a576b3a115524086c97bb51a3a2a3dab5264f0cd55dd8948c3933d82d`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-26).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes: `goal/request-queue` fast-forwarded `61faf6c` → `967c69c`, 3 commits (2 research: R-20261225-002 and -003, the prep for 12-26 and M6 passing; 1 mixed: the 2026-12-25 freeze). The watcher records the move as one ref event, class research; main unchanged at `d4b03d1` | yes: the freeze commit's day-6 log entry |
| openai-math | none | none |
| three-constants | none | none |

The only research activity observed is again the station's own (seventh day). M2 mapped the day: 5 candidates (1 changed, self-observation with no question links; 4 unchanged; 0 unknown), all valid and pending Leo's review (payload `93bce302…`). J(t) and Φ(t) are not reported: one active source, and today's candidates are unreviewed.

**Freeze-day checks.**
- CTE-001 §4: the freeze record stands. `cte-001/watcher-v1` is still absent from GitHub (`git ls-remote`, 16:10 EST). The tag push stays with Leo.
- CTE-001: no arm was run at this freeze. Arms A and B were approved and run on 12-24; the stored freeze instructions still list their go-ahead as open, which is out of date (recorded in the runbook, not acted on).
- PREREG-001 window rule: the M5 soak, A2 on the host (R-20261222-001 tasks 2, 3) and per-stream logging (R-20261222-002 task 2) missed their due time for the second time and are **blocked**. The outside observer (R-20261222-001 task 4) missed for the first time and is re-dated to the 2026-12-27 freeze; the miss is kept in `missed_due`.
- Audience comparison: no rule falls due today under Amendment 1. No paid generation ran.

**Queue.** No new request. R-20261222-001: 2 tasks blocked, observer re-dated. R-20261222-002: per-stream logging blocked; ceremony tasks unchanged. R-20261224-001 still blocked on the tag push; R-20261219-003 still blocked; R-20261219-002 recurring. Runbook: `broadcast/runbook/2026-12-27.md`.

**Failures.**
1. Three tasks missed their due time a second time (M5 soak, A2 on the host, per-stream logging): no host access. Now blocked.
2. The outside observer missed its registered due time (2026-12-26): no answer on where it runs and no stream to observe.
3. The first watcher launch did not run: it was wrapped in `/usr/bin/time`, which is not installed in this session. Re-run under a Python wrapper that records wall and child CPU time; only that run exists. Nothing was written by the failed launch.

**Receipt costs.**
- Watcher: 1 run, 434.9 s wall, 710.9 s CPU, 1.219 GB storage, $0.
- Mapping: 1 day, under 1 s.
- Validate: valid, 0 errors, 0 warnings. Tests: 43 passed (95.1 s).
- Generation: 0 voice credits.
- Leo: 0 minutes during the freeze.
- Agent time: about 25 min.
- Tokens: not observable (null).

### 2026-12-27, day 8 (production freeze, 16:05 EST; unattended, as the daily scheduled task)

**Distance.** `L_t` = **4 h** (unchanged since the 12-25 18:17 entry).
- `v_move` = **0 h**. No milestone test passed since the last entry.
- `v_learn` = **0 h**. No re-estimates.
- Remaining: M5 4 h, all of it the 2-hour soak on the host with a forced restart (code built and tested locally). A2 on the host, per-stream logging and the outside observer ride with it.

**Calendar.** 79.8 h to the latest start (2026-12-30 23:59 EST), measured at 16:10 EST. **Slack ≈ 75.8 h** if the remaining 4 estimated work hours were done back to back. Work hours are not the constraint; host access is. With the outside observer now blocked too, every remaining pre-ceremony task is behind Leo's input. If the host is not available by about the evening of 12-28, the 12-29 go/no-go fails and the ceremony moves. The acceptance run's own 24 h is critical-path time on top.

**Observation.** One run, `20261227T210552Z`, completeness 5/5, none unavailable. Receipt sha256 `e4737e2bdd4df922b746c16901b31e53b87cc72f82cedd9b1b5d608a39e45041`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-27).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes: `goal/request-queue` fast-forwarded `967c69c` → `c30c2dc`, 1 commit (mixed: the 2026-12-26 freeze). The watcher records the move as one ref event, class research; main unchanged at `d4b03d1` | yes: the freeze commit's day-7 log entry |
| openai-math | **yes:** main fast-forwarded `25d68c0` → `0364b3e`, 2 research commits (`5fb5af0` "Add December 25 mathematics manuscripts and Lean formalizations"; merge of PR #11 "codex/update-12-25", committed 2026-12-26 23:10 PST), 20,964 files changed. The source's changelog claims a proof of the Birch and Swinnerton-Dyer conjecture for abelian varieties over number fields (eight manuscripts, Lean formalizations, comparator challenges) and a one-sentence correction to the 12-19 finiteness paper. **Claimed, not verified**: the studio read the changelog text only (read-only blobless clone in `/tmp/untrusted`); nothing was built or checked | none |
| three-constants | none | none |

First outside research development since 2026-12-19 (eight days of self-observation only). M2 mapped the day: 5 candidates (2 changed: openai-math, linked to Q-001 and Q-004, and season-zero-kickoff self-observation; 3 unchanged; 0 unknown), all valid and pending Leo's review (payload `bb8d4051…`). The 12-26 candidates are also still pending. J(t) and Φ(t) are not reported: candidates are unreviewed.

**Freeze-day checks.**
- CTE-001 §4: the freeze record stands. `cte-001/watcher-v1` is still absent from GitHub (`git ls-remote`, 16:06 EST). The tag push stays with Leo.
- CTE-001: no arm was run at this freeze (arms A and B were approved and run on 12-24).
- PREREG-001 window rule: the outside observer (R-20261222-001 task 4) missed its due time for the second time (12-26, then 12-27) and is **blocked**. The second-source check (R-20261222-002 task 3) is due at the 12-28 freeze and depends on the blocked host.
- PRs #2–#5 still open, none merged (GitHub API, 16:06 EST); no rebase.
- Audience comparison: no rule falls due today under Amendment 1. No paid generation ran.

**Queue.** No new request. R-20261222-001: observer blocked (second miss). R-20261222-002 unchanged. R-20261224-001 still blocked on the tag push; R-20261219-003 still blocked; R-20261219-002 recurring. Runbook: `broadcast/runbook/2026-12-28.md`.

**Failures.**
1. The outside observer missed its due time a second time: no answer on where it runs and no stream to observe. Now blocked.
2. No signed run sheet for 2026-12-27: no "start prep" arrived, so A3 has no measurement for 12-27.

**Receipt costs.**
- Watcher: 1 run, 250.1 s wall, 461.2 s CPU, 1.220 GB storage, $0.
- Mapping: 1 day, under 1 s.
- Reading the openai-math changelog: blobless clone and one `git diff` of `history.md`, under 5 min wall, $0.
- Validate: valid, 0 errors, 0 warnings. Tests: 43 passed (86.1 s).
- Generation: 0 voice credits.
- Leo: 0 minutes during the freeze.
- Agent time: about 25 min.
- Tokens: not observable (null).

### 2026-12-27, 16:43 EST: Leo's answers (R-20261227-001)

- **Outside observer:** Leo chose to run it locally on his machine. Built and tested as `broadcast/observer/` (4 tests). One real off-host sample of the public HLS played at 16:49 EST: H.264 High 1280×720 30 fps, AAC 48 kHz, 0 decode errors, −20.9 dB, station 0's programme (not M5). The observer task (R-20261222-001 task 4) is back to in progress. It still needs a running M5 stream and Leo starting the observer.
- **M6 / A3:** prep for 2026-12-28 started at 16:43:00 EST, the time of Leo's message (`RS-20261228-A`, 3 rendered segments, 99 s). The clock stops at his "approve".
- **M2:** all 10 pending candidates (12-26, 12-27) accepted by Leo and promoted.
- **Budget (§8 item 2):** $20 a day for paid generation on station programming. Station-programming spend so far: $0.
- **Episode:** Ext 06 *The Leading Coefficient* (Leo's own request, outside the cap): 4,016 voice credits, $0.48, 1 retake. Exported v1, awaiting approval.
- **Distance:** `L_t` = 4 h, unchanged. The observer is code-complete; its test still needs M5 on the host. `v_move` 0 h.

**Receipt costs.**
- Voice credits: 4,016 ($0.48), episode.
- Machine time: observer tests and the live-HLS check under 3 min; episode split, build and export about 6 min.
- Running voice-credit total (station era): 12,473.

### 2026-12-27, 17:11 EST: prep for 2026-12-28 approved

Leo: "approved" (R-20261227-002). `RS-20261228-A`: started 16:43:00, approved 17:11:14, **28.2 min**, so A3 was met. This is the second timed prep: 12-26 took 1.5 min, and 12-27 had no signed sheet. The 28.2 min is wall clock from Leo's "start prep" to his "approve". In between, the session also built the observer and produced Ext 06, so the figure overstates Leo's own effort; it is reported as registered. The sheet validates.

### 2026-12-27, 17:15 EST: tag on GitHub; observer live

- CTE-001 §4: Leo pushed `cte-001/watcher-v1`. On GitHub it is annotated tag `7ef3b10`, peeled to the frozen `01496f3`. R-20261224-001 is done.
- Outside observer: running on Leo's machine against the public HLS (Leo, R-20261227-003). It observes station 0's current programme until M5 runs on the host.
- Host route: from the cloud session, a TCP connection to the stream host's port 22 is refused (5.161.247.95, 17:15 EST). The session cannot reach the host directly; it has to go through Leo's machine.

### 2026-12-28, day 9 (production freeze, 16:05 EST; unattended, as the daily scheduled task)

**Distance.** `L_t` = **4 h** (unchanged since the 12-25 18:17 entry).
- `v_move` = **0 h**. No milestone test passed since the last entry. The outside observer went live on Leo's machine (12-27 17:15 EST), but its test is matching an M5 run, which has not happened.
- `v_learn` = **0 h**. No re-estimates.
- Remaining: M5 4 h, all of it the 2-hour soak on the host with a forced restart (code built and tested locally). A2 on the host, per-stream logging, the second-source check and the observer's match ride with it.

**Calendar.** 55.8 h to the latest start (2026-12-30 23:59 EST), measured at 16:12 EST. **Slack ≈ 51.8 h** if the remaining 4 estimated work hours were done back to back. Work hours are not the constraint; host access is. A go at the 12-29 freeze needs the soak, the second-source check and a signed run sheet for 12-29 by 16:05 EST tomorrow; none has started. If the ceremony moves to 12-30, the acceptance run can still start by the latest start, but without room for a second attempt.

**Observation.** One run, `20261228T210619Z`, completeness 5/5, none unavailable. Receipt sha256 `c8203044bc558cd7033e8752ef623381bb1128f2140b0975d1349387225107e0`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-28).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes (self-observation): `goal/request-queue` fast-forwarded `c30c2dc` → `31f5b92`, 4 mixed commits (the 12-27 freeze and R-20261227-001 to -003). Tag added: `cte-001/watcher-v1` = `7ef3b10`, which peels to `01496f3`. Main unchanged at `d4b03d1` | yes: the log entries in those commits |
| openai-math | none (main still `0364b3e`; the 12-27 BSD claim stays claimed, not verified) | none |
| three-constants | none | none |

No outside research development today. M2 mapped the day: 5 candidates (1 changed: season-zero-kickoff, self-observation; 4 unchanged; 0 unknown), valid, pending Leo's review (payload `1552748a…`). J(t) and Φ(t) are not reported: candidates are unreviewed.

**Freeze-day checks.**
- CTE-001 §4: the tag `cte-001/watcher-v1` is on GitHub and peels to the frozen `01496f3` (checked by fetch, 16:05 EST, and seen by the watcher as a ref added). The freeze record is complete. No arm was run.
- PREREG-001 window rule: the second-source check (R-20261222-002 task 3) missed its due time (12-28) for the first time; now due 12-29. The outside observer (R-20261222-001 task 4) passed its 12-27 due time and is **blocked** on M5 (its own side is done). The host route (R-20261227-003 task 2) is due 12-29.
- PRs #2–#5 still open, none merged (GitHub API, 16:06 EST); no rebase.
- Audience comparison: no rule falls due today under Amendment 1. No paid generation ran at this freeze; station-programming spend $0 of the $20 cap.

**Queue.** No new request. R-20261227-001 and -002 closed (done). R-20261227-003: host route carried. R-20261222-001: observer blocked with M5. R-20261222-002: second-source check first miss. R-20261219-003 still blocked; R-20261219-002 recurring. Runbook: `broadcast/runbook/2026-12-29.md`.

**Studio work outside the queue.** The Project shows two episodes produced this morning in a separate session on Leo's own requests: *The Fourth Instrument* (15,194 credits ≈ $1.82, as its sheet reports) and *What Survives Sunday?* (15,481 credits ≈ $1.86). Both exported v1, awaiting approval; their code is on local branches on Leo's machine, not pushed. Not station programming, so outside the cap. The freeze did not recheck their credits.

**Failures.**
1. The second-source check missed its due time (first miss): no host and no second X source.
2. No signed run sheet for 2026-12-29 yet: no "start prep" arrived.
3. The host route could not be worked on: this scheduled run is cloud-only, with no link to Leo's Mac.

**Receipt costs.**
- Watcher: 1 run, 244.8 s wall, 452.5 s CPU, 1.220 GB storage, $0.
- Mapping: 1 day, under 1 s.
- Validate: valid, 0 errors, 0 warnings (73 events, 35 claims). Tests: 47 passed (88.9 s).
- Generation at the freeze: 0 voice credits. Running voice-credit total (station era): 43,148 (12,473 + 30,675 reported by this morning's two sheets).
- Leo: 0 minutes during the freeze.
- Agent time: about 20 min.
- Tokens: not observable (null).

### 2026-12-29, day 10 (production freeze, 16:05 EST; unattended, as the daily scheduled task)

**Distance.** `L_t` = **4 h** (unchanged since the 12-25 18:17 entry).
- `v_move` = **0 h**. No milestone test passed since the last entry.
- `v_learn` = **0 h**. No re-estimates.
- Remaining: M5 4 h, all of it the 2-hour soak on the host with a forced restart (code built and tested locally). A2 on the host, per-stream logging, the second-source check and the observer's match ride with it.

**Calendar.** 31.7 h to the latest start (2026-12-30 23:59 EST), measured at 16:14 EST. **Slack ≈ 27.7 h** if the remaining 4 estimated work hours were done back to back. Work hours are not the constraint; host access, a second private X source and a signed run sheet are. **Go/no-go at this freeze: NO-GO** (no signed sheet for 12-29, no soak, no second source, no observer match). The ceremony was not held on 12-29. 12-30 is the last day the acceptance run can start and still meet A6; there is no room for a second attempt.

**Observation.** One run, `20261229T210616Z`, completeness 5/5, none unavailable. Receipt sha256 `6b13ba1f1afeb0ba805244700fae60722b7cadf78abce225e4ce36bbfb6a0da6`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-29).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes (self-observation): `goal/request-queue` fast-forwarded `31f5b92` → `5e16317`, 1 mixed commit (the 12-28 freeze). No refs added or removed; main unchanged at `d4b03d1` | yes: the log entry in that commit |
| openai-math | none (the 12-27 BSD claim stays claimed, not verified) | none |
| three-constants | none | none |

No outside research development today. M2 mapped the day: 5 candidates (1 changed: season-zero-kickoff, self-observation; 4 unchanged; 0 unknown), valid, pending Leo's review (payload `b55db8f9…`), alongside the 5 still pending from 12-28. J(t) and Φ(t) are not reported: candidates are unreviewed.

**Freeze-day checks.**
- CTE-001 §4: tag `cte-001/watcher-v1` still on GitHub as `7ef3b10`, peeling to the frozen `01496f3` (GitHub API, 16:15 EST). No arm was run.
- PREREG-001 go/no-go (R-20261222-002 task 7) fell due today: **no-go**, recorded as done with the reasons.
- Window rule: the second-source check (R-20261222-002 task 3) missed its due time a second time and is now **blocked**, to Leo as a decision. The host route (R-20261227-003 task 2) and Leo's loop totals (R-20261222-002 task 4) missed for the first time; both now due 12-30.
- PRs #2–#5 still open, none merged (GitHub API, 16:06 EST); no rebase.
- Audience comparison: no rule falls due today under Amendment 1 (control L ends at the ceremony, which did not happen). No paid generation ran at this freeze; station-programming spend $0 of the $20 cap.

**Queue.** No new request since R-20261227-003. Runbook: `broadcast/runbook/2026-12-30.md`. No studio work was queued; `gods-vs-monsters` unchanged at `e3b0cb5`. No new studio work appeared in the Project since the 12-28 freeze.

**Failures.**
1. Go/no-go was no-go; the ceremony proposed for the evening of 12-29 did not happen.
2. The second-source check missed a second time and is blocked.
3. No signed run sheet for 2026-12-29: no "start prep" arrived.
4. The host route could not be worked on (first miss): this scheduled run is cloud-only, with no link to Leo's Mac.

**Receipt costs.**
- Watcher: 1 run, 452.6 s wall, 572.8 s CPU, 1.220 GB storage, $0. Running: 11 runs, 3,421.1 s wall, 5,389.2 s CPU.
- Mapping: 1 day, under 1 s.
- Validate: valid, 0 errors, 0 warnings. Tests: 47 passed (92.0 s).
- Generation at the freeze: 0 voice credits. Running voice-credit total (station era): 43,148.
- Leo: 0 minutes during the freeze.
- Agent time: about 20 min.
- Tokens: not observable (null).

### 2026-12-30, day 11 (production freeze, 16:05 EST; unattended, as the daily scheduled task)

**Distance.** `L_t` = **4 h** (unchanged since the 12-25 18:17 entry).
- `v_move` = **0 h**. No milestone test passed since the last entry.
- `v_learn` = **0 h**. No re-estimates.
- Remaining: M5 4 h, all of it the 2-hour soak on the host with a forced restart (code built and tested locally). A2 on the host, per-stream logging, the second-source check and the observer's match ride with it.

**Calendar.** **7.8 h** to the latest start (2026-12-30 23:59 EST), measured at 16:12 EST. **Slack ≈ 3.8 h** if the remaining 4 estimated work hours were done back to back starting now. Work hours are not the constraint; host access, a signed run sheet and Leo's choice on the second source are, and none has arrived since 12-27. This is the last freeze before the latest start. If the run has not started by 23:59 EST, A6 is not met, and the 12-31 freeze records it, resolves `frc-006` and writes the final outcome report.

**Observation.** One run, `20261230T210621Z`, completeness 5/5, none unavailable. Receipt sha256 `8aa0ddb461f5a6e0331008d75c4679c6fd45874db156d73396f21741aba34718`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-30).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes (self-observation): `goal/request-queue` fast-forwarded `5e16317` → `2cc4b32`, 1 mixed commit (the 12-29 freeze). No refs added or removed; main unchanged at `d4b03d1` | yes: the log entry in that commit |
| openai-math | none (the 12-27 BSD claim stays claimed, not verified) | none |
| three-constants | none | none |

No outside research development today. M2 mapped the day: 5 candidates (1 changed: season-zero-kickoff, self-observation; 4 unchanged; 0 unknown), valid, pending Leo's review (payload `d8e99de1…`), with the 10 still pending from 12-28 and 12-29. J(t) and Φ(t) are not reported: candidates are unreviewed.

**Freeze-day checks.**
- CTE-001 §4: tag `cte-001/watcher-v1` still on GitHub as `7ef3b10`, peeling to the frozen `01496f3` (GitHub API, 16:07 EST). No arm was run.
- PREREG-001 A6: today is the latest start date. The run has not started; recorded on R-20261222-001 task 8 with the hours left.
- Window rule: the host route (R-20261227-003 task 2) and Leo's loop totals (R-20261222-002 task 4) missed their due time a second time and are now **blocked**, to Leo as decisions 1 and 2.
- PRs #2–#5 still open, none merged (GitHub API, 16:06 EST); no rebase.
- Audience comparison: no rule falls due today under Amendment 1 (control L ends at the ceremony, which has not happened). No paid generation ran at this freeze; station-programming spend $0 of the $20 cap.

**Queue.** No new request since R-20261227-003. Runbook: `broadcast/runbook/2026-12-31.md`. No studio work was queued; `gods-vs-monsters` unchanged at `e3b0cb5`.

**Studio work outside the queue.** The Project shows two episodes made since the last freeze in separate sessions on Leo's own requests: *The Three Weeks* (12-29 evening, 31:02, 23,021 credits ≈ $2.76) and *The Return of Magic* (12-30 morning, 88:27, 87,863 credits ≈ $10.54 including v2), as their sheets report. Both exported, awaiting approval; their code is on local branches, not pushed. Not station programming, so outside the cap. The freeze did not recheck their credits.

**Failures.**
1. The host route missed a second time and is blocked: this scheduled run is cloud-only, and no session on Leo's Mac reached the host.
2. Leo's warmup-loop totals missed a second time and are blocked.
3. No signed run sheet for 2026-12-30: no "start prep" arrived. The ceremony has not been held.
4. With 7.8 h to the latest start and the host unreached, A6 is at risk of not being met tonight.

**Receipt costs.**
- Watcher: 1 run, 357.2 s wall, 677.7 s CPU, 1.220 GB storage, $0. Running: 12 runs, 3,778.3 s wall, 6,066.9 s CPU.
- Mapping: 1 day, under 1 s.
- Validate: valid, 0 errors, 0 warnings (73 events, 35 claims). Tests: 47 passed (92.6 s).
- Generation at the freeze: 0 voice credits. Running voice-credit total (station era): 154,032 (43,148 + 23,021 + 87,863 reported by the two new sheets).
- Leo: 0 minutes during the freeze.
- Agent time: about 20 min.
- Tokens: not observable (null).

### 2026-12-31, day 12 (production freeze, 16:05 EST; unattended, as the daily scheduled task): goal closed, not met

**Outcome.** The latest start for the acceptance run (2026-12-30 23:59 EST) passed with no run started. **A6 is not met, and with it A1.** A3 was met (1.5 and 28.2 min preps); A2, A4 and A5 were shown off air only. `frc-006` resolved **negative** (`evt-20261231-goal-006`, `NEG-035`). Final outcome report: [`PREREG-001-OUTCOME.md`](PREREG-001-OUTCOME.md). This is the last daily entry for the goal; `clm-goal-002` stays open.

**Distance.** `L_t` = **4 h** (final; unchanged since 2026-12-25 18:17 EST).
- `v_move` = **0 h**. No milestone test passed since the last entry.
- `v_learn` = **0 h**. No re-estimates.
- Remaining at close: M5 4 h (the 2-hour soak on the host with a forced restart), then M7.

**Calendar.** Slack to 2026-12-30 23:59 EST: **−16.2 h** (the latest start passed 16.2 h before this freeze's 16:12 EST measurement). The goal's own deadline is 2026-12-31 23:59 EST, 7.8 h away, but a 24-hour run started now cannot end by it.

**Observation.** One run, `20261231T210559Z`, completeness 5/5, none unavailable. Receipt sha256 `898175a91c56837393a73c420e35a750588156ad741b144ee3012531774dd0dc`. **Cold cache:** a fresh session, so all five mirrors were cloned from scratch. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2026-12-31).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes (self-observation): `goal/request-queue` fast-forwarded `2cc4b32` → `68c0b89`, 1 mixed commit (the 12-30 freeze). No refs added or removed; main unchanged at `d4b03d1` | yes: the log entry in that commit |
| openai-math | none (the 12-27 BSD claim stays claimed, not verified) | none |
| three-constants | none | none |

No outside research development today. M2 mapped the day: 5 candidates (1 changed: season-zero-kickoff, self-observation; 4 unchanged; 0 unknown), valid, pending Leo's review (payload `b34055c1…`), with the 15 still pending from 12-28 to 12-30. J(t) and Φ(t) are not reported: candidates are unreviewed.

**Freeze-day checks.**
- PREREG-001 A6: latest start passed without a run. Recorded on R-20261222-001 task 8 (blocked); outcome report written (task 10, done); `frc-006` resolved; ledger event, negative result and timeline entry added.
- R-20261222-002 tasks 5 and 6 (ceremony, first swap) moved to blocked: their purpose was the acceptance run; holding them now is Leo's decision.
- R-20261222-001 asked that TRC-PILOT-001 P1 stay outside the experiment until this result was recorded. It is now recorded; P1 is not started (no request for it).
- CTE-001 §4: tag `cte-001/watcher-v1` still on GitHub as `7ef3b10`, peeling to the frozen `01496f3` (GitHub API, 16:11 EST). No arm was run.
- PRs #2–#5 still open, none merged (GitHub API, 16:06 EST); no rebase.
- Audience comparison: no rule falls due (Amendment 1: control L ends at the ceremony, which did not happen). It closes with **no treatment day**. No paid generation ran at this freeze; station-programming spend $0 of the $20 cap.

**Queue.** No new request since R-20261227-003. Runbook: `broadcast/runbook/2027-01-01.md`. No studio work was queued; `gods-vs-monsters` unchanged at `e3b0cb5`.

**Studio work outside the queue.** The Project shows one episode made since the last freeze in a separate session on Leo's own request: *The Scholar's Mirror* (12-30 evening, 27:11, 29,557 credits ≈ $3.55), as its sheet reports. Exported v1, awaiting approval; its code is on a local branch, not pushed. Not station programming, so outside the cap. The freeze did not recheck its credits.

**Failures.**
1. PREREG-001 not met: no acceptance run started by the latest start.
2. The host was never reached by any session (R-20261227-003 blocked since 12-30).
3. No signed run sheet for any day after 2026-12-28; the ceremony was never held; Leo's loop totals never arrived.

**Receipt costs.**
- Watcher: 1 run, 327.4 s wall, 537.0 s CPU, 1.220 GB storage, $0. Running: 13 runs, 4,105.7 s wall, 6,603.9 s CPU.
- Mapping: 1 day, under 1 s.
- Validate: valid, 0 errors, 0 warnings (74 events, 35 claims, 6 forecasts). Tests: 47 passed (101.9 s).
- Generation at the freeze: 0 voice credits. Running voice-credit total (station era, final): 183,589 (154,032 + 29,557 reported by the new sheet).
- Leo: 0 minutes during the freeze.
- Agent time: about 30 min.
- Tokens: not observable (null).

### 2027-01-01, post-close entry (production freeze, 16:05 EST; unattended, as the daily scheduled task)

PREREG-001 closed as not met on 2026-12-31; this entry is not a goal day. The stored freeze instructions still ask for a daily entry, so the freeze keeps the log as observation only until Leo decides what follows (runbook 2027-01-02, decision 1).

**Distance.** `L_t` = **4 h** (final, frozen at close). `v_move` = **0 h**, `v_learn` = **0 h**.

**Calendar.** Slack to 2026-12-30 23:59 EST: **−40.2 h** (measured 16:13 EST). The goal's own deadline, 2026-12-31 23:59 EST, passed 16.2 h ago.

**Observation.** One complete run, `20270101T210812Z`, completeness 5/5, none unavailable. Receipt sha256 `b85608841ccfd669d6c8a1402abbb3a0bddb44b881136869d2006f2a575925f4`, parent `898175a9…`. **Cache:** a fresh (cold) session, but an earlier attempt, `20270101T210610Z`, was cut off after about 2 minutes by the session's command time limit. It wrote one observation (emad-dot-product, no change) and no receipt, and left partial mirrors, so the complete run saw emad-dot-product and pequalnp-proofs as warm and the other three as cold. The watcher is unchanged at the frozen `01496f3`.

**Per-source developments (2027-01-01).**

| Source | Research | Instrumentation |
| :-- | :-- | :-- |
| emad-dot-product | none | none |
| pequalnp-proofs | none | none |
| season-zero-kickoff | yes (self-observation): `goal/request-queue` fast-forwarded `68c0b89` → `c4498d3`, 1 mixed commit (the 12-31 freeze). Main unchanged at `d4b03d1` | yes: the log entry in that commit |
| openai-math | **yes**: main `0364b3e` → `a2bbc6f`, "Merge pull request #12 from openai/codex/update-12-31", 94,055 files changed. `history.md` (read from a blobless clone, not built or run) adds families 388–391: Navier–Stokes blowup, Newtonian N-body escape and computation, failure of cosmic censorship in vacuum, and the 29-paper "arithmetic tensor curve" series claiming GRH and Generalized Ramanujan for GL(n) with Langlands reciprocity. 33 Lean comparator challenge statements added. **Claimed, not verified** | none |
| three-constants | none | none |

M2 mapped the day: 5 candidates (2 changed: openai-math, season-zero-kickoff; 3 unchanged; 0 unknown), valid, pending Leo's review (payload `fb9242b6…`), with the 20 still pending from 12-28 to 12-31. J(t) and Φ(t) are not reported: candidates are unreviewed.

**Freeze-day checks.** No CTE-001 or PREREG-001 rule falls due today: PREREG-001 is closed and its audience comparison closed with no treatment day. CTE-001 §4: tag `cte-001/watcher-v1` still `7ef3b10` → `01496f3` (GitHub API, 16:13 EST); no arm run. PRs #2–#5 still open, none merged; no rebase.

**Queue.** No new request since R-20261227-003. Runbook: `broadcast/runbook/2027-01-02.md`. No studio work queued or made outside the queue; `gods-vs-monsters` unchanged at `e3b0cb5`.

**Failures.**
1. The first watcher attempt was killed by the session's 2-minute command limit (an operator error in this freeze, not a watcher fault). Its partial observation stays on disk; it has no receipt.
2. Carried: the host was never reached; no signed run sheet after 2026-12-28; no ceremony; Leo's loop totals never arrived.

**Receipt costs.**
- Watcher: 1 complete run, 236.4 s wall, 447.6 s CPU, 2.419 GB storage, $0; plus the interrupted attempt, about 120 s wall (CPU not recorded). Running: 14 complete runs, 4,342.1 s wall, 7,051.5 s CPU.
- Mapping: 1 day, 0.1 s.
- Validate: valid, 0 errors, 0 warnings (74 events, 35 claims, 6 forecasts). Tests: 47 passed (82.4 s).
- Generation at the freeze: 0 voice credits. Running voice-credit total (station era): 183,589 (unchanged).
- Leo: 0 minutes during the freeze.
- Agent time: about 25 min.
- Tokens: not observable (null).
