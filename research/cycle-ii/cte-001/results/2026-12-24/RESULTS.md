# CTE-001 results · first run of arms A, B and C (2026-12-24)

**Authorized:** arms A and B by Leo, 2026-12-24 16:58 ET ("CTE-001 arms a and b approved", R-20261224-001). Arm C needs no authorization (protocol §9).
**Run by:** Claude in the Future Radio studio session, 17:15–18:25 ET. Every run is kept here (observations, score, timing), failed or not.

## Setup, and what matches the registration

- **Frozen artifacts, checked before use** (a git worktree at the frozen commit `01496f3`):
  - `build_snapshot.py` sha256 `fc6fcf77…20ff`;
  - `score.py` `dff8f5cd…88b0`;
  - `watcher.py` `89df0e5f…7a18`.

  All three match §3a and §4.
- **Fixtures.** Both were built from the frozen generator and the watch list as it was at the freeze (3 sources plus the planted unreachable one), using the 2026-12-24 network mirrors as the object store.
  - **Calibration:** the answer key reproduces byte for byte (sha256 `6b19a8d8…6960`, as registered).
  - **G1:** built from `seed_G1 = 8b8f526b…7622`, exactly once. Answer key sha256 `0c76c160d73f6c90d9b208519f669c9b00e2cef45d6ff26dc50e725fe4670a9e` (`answer_key_g1.json`). The seed was not regenerated.
- **Isolation.**
  - The answer keys were moved out of the fixture directories before any agent ran. Their new location was not given to any arm.
  - Each agent got its own run directory with `TASK.md` (the identical task specification for all arms) and `watchlist.json`. The prompt is in `PROMPT.txt`.
  - Arm B also got `previous_observation/` (the day-0 state). Arm A did not (§2).
- **Agents.** Each run was one fresh general-purpose sub-agent of this session (model `claude-opus-5-5` as configured), told to use only the shell and git and not to use any watcher code. Arms A and B ran as two batches of 10 concurrent agents: calibration first, then G1. Within each batch A and B ran side by side, so they shared the same load.
- **Arm C.** The frozen watcher was run from the `01496f3` worktree: 5 runs per fixture, the first cold and the rest reusing its cache. The calibration and G1 sequences ran in parallel with each other. The first runs also overlapped the A/B agent batches.

## Results (min · median · max over runs; scores from the frozen `score.py`)

| Fixture | Arm | Runs | Statuses correct (of 4) | Set items (TP / expected) | Attributes correct | Perfect runs | Wall s | Agent tokens (reported) |
|---|---|---|---|---|---|---|---|---|
| calibration | A | 5 | 1 · 1 · 1 | 0 / 10 | 0 / 0 | 0 | 9.5 · 10.1 · 11.7 | 62,859 · 63,913 · 64,100 |
| calibration | B | 5 | 4 · 4 · 4 | 10 / 10 | 20 / 20 | **5** | 180 · 408 · 793 | 73,147 · 76,284 · 82,200 |
| calibration | C | 5 | 3 · 3 · 3 | 10 / 10 | 20 / 20 | 0 | 842 · 904 · 905 | 0 |
| G1 | A | 5 | 1 · 1 · 1 | 0 / 11 | 0 / 0 | 0 | 9.7 · 10.9 · 558 | 62,953 · 63,096 · 70,283 |
| G1 | B | 5 | 4 · 4 · 4 | 11 / 11 | 25 / 25 | **5** | 181 · 613 · 856 | 76,145 · 77,473 · 82,711 |
| G1 | C | 5 | 3 · 3 · 3 | 11 / 11 | 25 / 25 | 0 | 840 · 901 · 901 | 0 |

The exact per-run figures are in `runs.json`. That file is authoritative over this table. The 20 agent runs reported 1,417,620 tokens in total.

## What happened, per arm

- **A (no memory)** cannot detect change. Every run reported the three reachable sources as `baseline` and the unreachable one as `observation_unavailable`: 1 of 4 statuses, 0 items. This is the informational handicap the protocol designed in (§2). It measures the value of memory, not the solver's skill. A is cheap in wall time (about 10 s; one run took 558 s because it tried to fetch pequalnp-proofs), but each run still cost about 63k agent tokens.
- **B (agent with the previous observation)** was perfect in all 10 runs, on both fixtures. On pequalnp-proofs, every B run compared refs with `git ls-remote` and skipped the 1.2 GB fetch. That is correct here, since every ref was unchanged, and it is why B's wall times are shorter than C's. Several B runs had to work around the partial (blobless) remotes with `--filter=blob:none`.
- **C (frozen watcher)** reported every item and attribute it observed correctly on both fixtures, including G1. So the frozen watcher generalizes to the unseen instances within the declared generator. But in **all 10 runs** it marked pequalnp-proofs `observation_unavailable` instead of `verified_no_change`: its fetch failed with "bad pack header" or hit its 900 s timeout. It never reported a false change or a false no-change. The cache never completed, so the runs labeled "warm" were effectively cold for that source.

## Confounds, stated rather than corrected

1. **Load.** Arm C's calibration and G1 sequences ran in parallel. Their first runs also overlapped 10 concurrent agents, all fetching from the same 1.2 GB snapshot remote. The pre-freeze harness check, alone on the machine, fetched the same source in 578 s, inside the 900 s limit. C's failure on pequalnp is therefore at least partly an artifact of how these runs were scheduled. It is reported as the result anyway (§3a rule 4). A sequential re-run of arm C would be extra, visible runs, not a replacement; that is left to Leo.
2. **Wall time is not comparable across arms.** B's wall time comes from a different strategy (`ls-remote` for unchanged sources) under shared load. C's wall time is dominated by the timeout. Per §7, savings are reported per resource. Wall time here is a trade-off, not a saving.
3. **Tokens** are the per-run totals the agent harness reported (`subagent_tokens`). Their composition (input, output, cached) is not observable. Arm C uses no tokens.
4. **CPU seconds** for the agent arms were not measured (`null`). For arm C, the receipts count only the watcher's own process, so git subprocesses are under-counted. Treat it as unknown.
5. **Human minutes:** 0 for all arms during the runs. Setting up the experiment was agent time.

## Reading against §7

- **Accuracy:** B > C > A on both fixtures. C's only loss is a source it reported, correctly, as unobserved.
- **Savings, C − B:** tokens: C saves about 76k agent tokens per run (C uses 0). Wall time: no saving under these conditions (C was slower). USD: unknown for B (agent pricing is not observable here); $0 for C. Since C scores lower on accuracy, this is a **trade-off, not a win** (§7).
- **Break-even:** not stated. The per-run saving against B is unknown in USD and negative in wall time, and the acquisition cost is in `broadcast/watch/acquisition/`.
- **Scope:** this capability, these fixtures, these agents, this machine and load only.

## Second set: arm C alone, sequential (2026-12-25, extra runs approved by Leo, R-20261225-001)

Arm C was run one fixture at a time on a quiet machine: calibration first, then G1, with no agents running. The frozen worktree and fixtures were the same as on 2026-12-24. These are **extra** runs. The 2026-12-24 runs above are kept and still count.

| Fixture | Run | Cache | Statuses (of 4) | Items | Attributes | Perfect | Wall s | Note |
|---|---|---|---|---|---|---|---|---|
| calibration | 0 | cold | 4 | 10/10 | 20/20 | yes | 838.3 | pequalnp fetched within the 900 s limit |
| calibration | 1–4 | warm | 4 | 10/10 | 20/20 | yes | 1.27–1.32 | |
| G1 | 0 | cold | 3 | 11/11 | 25/25 | no | 900.6 | pequalnp fetch hit the 900 s timeout |
| G1 | 1 | warm (cache incomplete) | 3 | 11/11 | 25/25 | no | 900.5 | timed out again, but the fetched objects stayed in the mirror |
| G1 | 2–4 | warm | 4 | 11/11 | 25/25 | yes | 0.37–0.39 | |

**Reading.**
- On a quiet machine, the frozen watcher is perfect on both fixtures once its mirror is complete. It is then about 400 to 1,500 times faster in wall time than arm B's median, at zero agent tokens and $0.
- A cold mirror of pequalnp-proofs (1.2 GB, about 90k commits) takes about 840–900 s here, so the watcher's 900 s fetch limit sits right at the edge. Whether a cold run succeeds is a coin toss on this machine: it succeeded once in three cold attempts across both sets. A timed-out source is reported unavailable, never guessed.
- **So, against B, per §7:**
  - **Warm:** C matches B's accuracy (perfect) and saves about 76k tokens and minutes of wall time per run. That is a saving in every measured resource.
  - **Cold:** C can lose a source to the timeout. That is a trade-off, not a win.
- **Improvement candidates** (measured against the frozen version, never in place of it, §4): a longer or adaptive fetch timeout, and a `ls-remote` pre-check that skips the fetch when no ref moved (what every B run did).
