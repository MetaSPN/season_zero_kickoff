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

## 4. Freeze

The watcher is **frozen as the CTE-001 benchmark baseline once M1's acceptance test passes** (two consecutive daily observations; earliest 2026-12-20):
- tag `cte-001/watcher-v1` on the branch head that passed;
- record `watcher_version_sha256` here and in the PREREG-001 log.

Later improvements are measured against this frozen version, not in place of it.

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
