# CTE-001 · Capability transfer experiment 1: repository observation

**Preregistration · Cycle II · registered 2026-12-19 (about 16:40 EST), before any comparison run**
**Owner:** Leo Guinan · **Written up by:** Claude, in the Future Radio studio · **Design:** from an independent review Leo shared (2026-12-19, 16:35 EST)
**Tests:** `clm-cc-005` (solver compilation) on one capability: observing watched repositories for PREREG-001.
**Ledger:** `clm-cte-001` (proposal) · `rel-014` · `evt-20261219-cte-001`.

---

## 1. Question

When a recurring task is compiled from a general solver into a dedicated artifact, what does that save, what does it cost, and what is lost? The comparison must be against the strongest fair alternative, not an inefficient strawman.

## 2. Arms

| Arm | Description |
| :--- | :--- |
| **A · General solver** | An agent checks the repositories from the task description alone. It has a shell and git, but no watcher and no prior tooling. |
| **B · Tool-assisted solver** | An agent with git, the same task description, **and** the previous observation (`state/*.json` and the last observation files). |
| **C · Compiled solver** | The frozen watcher (§4), run unattended. |
| **D · Transferred (follow-on)** | A new operator inherits C from its README and acquisition history (§6). |

**What each arm isolates:** A is the cost of independent problem solving; B adds the value of accumulated observations; C adds the value of a specialized reusable capability; D is the cost of teaching a new participant to inherit it.

**A's handicap is informational, not a weaker solver.** Arm A is denied the previous observation by design, so the A–B difference measures the value of memory, not solver quality.

Every arm receives identical inputs:
- the same previous observation;
- the same repository snapshot;
- the same task specification: the observation fields in `broadcast/watch/README.md`, which are refs added, removed and moved, new default-branch commits with changed paths, instrumentation classification, and freshness status;
- the same acceptance criteria.

## 3. Snapshot and answer key

Live repositories change between runs, so arms are compared on a **frozen planted-change snapshot**:
1. Take local mirrors of the watched repositories at fixed refs (the day-0 baseline state).
2. Apply a scripted set of changes: commits on default branches, new and deleted branches, a non-fast-forward move, instrumentation-only commits, a range longer than the cap, and one unreachable source.
3. Serve the result as local git remotes.

**The answer key is known by construction**, from the script that planted the changes. It does not come from the watcher, so arm C is not graded against itself.

### 3a. Calibration and generalization

The calibration fixture was used to check the watcher **before** the freeze, so it can establish correctness but not generalization. The protocol therefore separates four tests:

| Test | Establishes |
| :--- | :--- |
| Calibration fixture (§3, seen before freeze) | Correctness against known requirements |
| **Unseen fixture G1** (generated after freeze) | Transfer to unfamiliar instances of the same predeclared change categories |
| Repeated executions | Performance variance |
| Adoption by a new operator (arm D) | Reproduction of the capability |

In questions:
- **Calibration:** can we reproduce what we already know?
- **Generalization:** can we handle new instances without further learning?
- **Economic comparison (arms A–C):** can we do it more cheaply than the alternative?
- **Inheritance (arm D):** can someone else acquire and extend the capability cheaply?

The harness itself (snapshot builder, generator, scorer, receipts) is part of what gets inherited. Later capabilities inherit the evaluation method along with the results.

**The unseen fixture is drawn from the predeclared change categories** in `research/cycle-ii/cte-001/build_snapshot.py` (`CHANGE_CATEGORIES`), using a **reserved seed that cannot be known until after the freeze**:

`seed_G1 = sha256("CTE-001-G1:" + <commit sha tagged cte-001/watcher-v1> + ":" + <payload_sha256 of the run receipt that passed M1>)`, as lowercase hex.

Both inputs are fixed by events on or after 2026-12-20, and anyone can verify them. Nothing has to be kept secret.

**This seed is verifiable but not manipulation-resistant.** The operator influences both inputs: which commit gets tagged, and which run produces the receipt. For this experiment, the protocol therefore commits to the following:
1. **The first qualifying receipt is used.** That is the receipt of the earliest run with watch date 2026-12-20 that completes M1's acceptance test (every watched source observed on 2026-12-19 and 2026-12-20, none unavailable), together with the commit whose `watcher.py` produced it.
2. **The seed is never regenerated** because a fixture looks unfavourable, too hard or too easy.
3. **Every run is preserved, failed or not, with its receipt.** The receipt chain (`parent_receipt_sha256`) makes any extra or discarded run visible, so seed-grinding would be detectable.
4. **The G1 result is reported whatever it is,** including if the frozen watcher fails.

For higher-stakes experiments, the seed should come from an independent public randomness beacon published after the freeze, so that no participant can influence it.

**What G1 can and cannot show.** G1 tests generalization *within the declared generator*: new instances of the ten predeclared change categories. It does not test arbitrary real-world repository behaviour. That boundary is deliberate and is stated with every result.

**Versions fixed now, before the seed exists.** The generator and scorer may not change before G1 is scored:
- generator `build_snapshot.py`, sha256 `fc6fcf7759138c06fb81a6c34b24569d91ac26bfb90af0dfa706afba318720ff`;
- scorer `score.py`, sha256 `dff8f5cd3b91879509d5061d94e52e56e51239584c87b37ec17fc9d2e3db88b0`;
- calibration answer key, sha256 `6b19a8d89a845704d2ce95df9cdf13f67e0095e1356308f67b72ab4919736960`.

**Generator checks done before the freeze, on test seeds only (not the reserved seed):**
- seeds `7e57` and `1`–`5` all build;
- on seed `7e57` the unfrozen watcher and the generator's answer key agree perfectly;
- with 256-bit hash seeds, the unchanged source is drawn uniformly (about 1,000 of 3,000 each).

These checks fixed two generator bugs:
- annotated tags were used as branch bases;
- a source could draw an empty plan. Only the drawn unchanged source may now be untouched.

Arms A, B and C are each scored on **both** fixtures. Calibration and G1 results are reported separately.

### 3b. Two kinds of compression

- **Computational compression** (arms A, B, C): how much less the compiled watcher costs than an agent, for an equivalent result on the same fixture.
- **Causal compression** (arm D): how much less a new operator must learn and do to acquire the capability: deploy it, verify it on G1, repair a planted fault, and extend the watchlist.

The cycle being measured is: discover → compile → independently verify → freeze → distribute → measure inheritance.

## 4. Freeze

The watcher is **frozen as the CTE-001 benchmark baseline once M1's acceptance test passes** (two consecutive daily observations; earliest 2026-12-20):
- tag `cte-001/watcher-v1` on the branch head that passed;
- record `watcher_version_sha256` here and in the PREREG-001 log.

Later improvements are measured against this frozen version, not in place of it.

**Freeze record (2026-12-20 production freeze).**
- M1 acceptance passed on the first run with watch date 2026-12-20: run `20261220T210539Z`. All three watched sources were observed on 2026-12-19 and 2026-12-20, with none unavailable. The receipt `payload_sha256` is `ff40132f41269a2e1475c4d49a8e2b7605fc86bc926dd3cb1c604a5ad3141a92`.
- Frozen commit: `01496f3e5c8693d14f0210c8293cb56416f507d3`, the goal/request-queue head that produced that run. `watcher_version_sha256` = `89df0e5fefcca4f9e600d587eb202335ca18dabab851d0425570d735ccf47a18`. It matches the receipt and `git show 01496f3:broadcast/watch/watcher.py`.
- Tag: annotated `cte-001/watcher-v1` → `01496f3`, **created in the studio workspace but not yet on GitHub**. The session's proxy refuses tag pushes and GitHub API tag writes (HTTP 403). The seed depends only on the commit hash, so it is unaffected. Pending: Leo pushes the tag (`git tag -a cte-001/watcher-v1 01496f3 -m "CTE-001 frozen watcher" && git push origin cte-001/watcher-v1`). **Done 2026-12-27:** Leo pushed it. `git ls-remote` at 17:15 EST shows annotated tag object `7ef3b10f9dea2589ba583177baff1369c9822274`, peeled to `01496f3e5c8693d14f0210c8293cb56416f507d3`.
- `seed_G1` = `8b8f526bdcb39b33fa766b1957805bcdfd2e1d05190f412cf356c89a48be7622`, which is sha256 of `CTE-001-G1:01496f3e5c8693d14f0210c8293cb56416f507d3:ff40132f41269a2e1475c4d49a8e2b7605fc86bc926dd3cb1c604a5ad3141a92`. Computed once and never to be regenerated. G1 has not been built or scored.
- After the freeze, the watch list grew from 3 to 5 sources (openai-math, three-constants). This changes `watchlist.json`, not `watcher.py`.

## 5. Measures

Each measure is kept in its own unit. There is no dollar conversion at this stage. **An unmeasured resource is recorded as unknown (`null`), never as zero.**

| Measure | Unit |
| :--- | :--- |
| Human minutes needed to start, supervise or correct a run | minutes |
| Agent execution time | wall-clock seconds |
| Agent tokens | tokens, when observable; otherwise `null` |
| Machine time | CPU and wall seconds |
| Storage | bytes |
| Accuracy | precision and recall per field against the answer key: refs added, removed, moved; new commits; changed paths; classification; status |
| Completeness | share of required fields produced; unavailable sources correctly reported as unavailable |
| Variance | spread across repetitions |

**Repetitions:** arms A and B, 5 runs each (agents vary between runs). Arm C, 5 runs: 1 cold and 4 warm (it is deterministic, so this mainly measures timing variance).

**Reporting rules:**
- Cold-cache and warm-cache results are **always reported separately**, never averaged together.
- Five runs give **preliminary evidence of variance**. They are not reliable estimates of tail performance. No percentile beyond min, median and max is reported.
- **Every arm, including C, is graded against the independent answer key (§3).** Reproducing the watcher's own earlier outputs counts for nothing.

## 6. Three accounting layers

| Layer | Records | Status |
| :--- | :--- | :--- |
| **Acquisition** | What it took to create the capability | `acquisition/M1-repo-watcher.v1.json` (open) |
| **Operation** | What it takes to run it | the per-run receipts |
| **Contribution** | Downstream work it enables or eliminates | not yet defined. It will link to Gitwood contribution accounting and the dividend model in Cycle I |

**Follow-on, arm D · Inheritance:** the cost for a new operator (a person or a fresh agent) to adopt the frozen watcher from its README and acquisition history, compared with the original acquisition cost. This is the teaching-versus-discovery asymmetry of layer 1 (`clm-th-002`) and layer 2 (`clm-cc-008`), measured on a real artifact.

## 7. Analysis rules, fixed in advance

- **Savings** are reported per resource, as arm C minus arm A and arm C minus arm B, with spread. Arm B is the primary comparison: it is the strongest fair alternative.
- **Break-even** is stated in runs: acquisition cost ÷ per-run saving against arm B, in each resource where both are measured. Where either side is unknown, break-even is unknown.
- **Accuracy:** an arm that saves resources but scores lower on accuracy is reported as a trade-off, not a win.
- **Scope:** results describe this capability, this snapshot and these agents. They do not generalize to "compilation" in general.

## 8. Scaling the protocol

After this capability, the same protocol can be repeated at each step of Future Radio production, without redesigning the measurement:
- research observation;
- synthesis;
- scripting;
- voice;
- animation;
- verification;
- broadcasting.

Each transfer is a separate experiment, preregistered on its own. If another operator launches a station, arm D measures how much of this development time they avoid.

## 9. Not yet authorized

Arms A and B use agent runs, which cost tokens and time. They will not be run until Leo gives the go-ahead. Arm C and the snapshot build need no paid services.

## 10. First runs (2026-12-24)

Arms A and B were authorized by Leo on 2026-12-24 at 16:58 ET (R-20261224-001). That evening, A, B and C each ran 5 times on the calibration fixture and 5 times on G1. G1 was built once from `seed_G1`, and its answer key sha256 is `0c76c160…0a9e`. Results, confounds and every run's files are in `research/cycle-ii/cte-001/results/2026-12-24/`.

- **B** was perfect in 10 of 10 runs.
- **A** got 1 of 4 statuses in every run, as designed.
- **C** got every observed item right on both fixtures. In all 10 of its runs, it reported pequalnp-proofs as `observation_unavailable` because of fetch failures under load. §7 counts that as a trade-off, not a win.

The tag `cte-001/watcher-v1` is still not on GitHub.
