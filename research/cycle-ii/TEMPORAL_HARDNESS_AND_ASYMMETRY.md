# Temporal Hardness and the Economics of Asymmetry

**Research note · Cycle II seed · Draft 0.1 · 2026-12-19**
**Owner:** Leo Guinan · **Drafted:** in conversation with an AI assistant (2026-12-19, about 11:18–13:11 EST) · **Integrated into the ledger:** Claude, in the Future Radio studio (2026-12-19T18:20Z)
**Status:** `proposal` / `unreviewed`. One elementary proposition (§2) is `internally_verified`. Nothing here is a new cryptographic result, describes an attack, or bears on resolving P vs NP.
**Ledger:** `clm-th-001` … `clm-th-005` in [`chronology/claims.jsonl`](../../chronology/claims.jsonl); events `evt-20261219-th-001` … `evt-20261219-th-006`; relationships `rel-006`, `rel-007`. Open question: **Q-003** (two-axis economics C(n, t)).

---

## 0. The one-paragraph version

The difficulty of a problem is not only a property of the problem. It is a property of the relationship between a **generator** that produces problems, a **solver** that does the work, and an **observer** that accumulates history. Intelligence is the accumulation of information that makes future problems cheaper. Security is keeping enough difficulty for unauthorized observers despite that accumulation. Both are uses of the same resource budget pointed in opposite directions. The proposals below turn that picture into quantities that can be measured.

- **Residual cost:** what a fresh challenge still costs, given a history.
- **Learning differential:** how fast that cost falls for the solver compared with the observer.
- **Net return on an observation:** future work avoided, minus what the observation cost.

---

## 1. Actors and the generator–observer game

| Role | Does | Accumulates |
| :--- | :--- | :--- |
| **Generator** `G` | Produces problems from a distribution | Nothing required |
| **Solver** `S` | Solves problems | Its own history |
| **Observer** `O` | Watches problems, solutions and intermediate work it has access to | History `H_t` |

Each generated problem may give an observer reusable information:
- solutions to individual instances;
- reusable intermediate computations;
- structural patterns;
- improved algorithms;
- compressed representations of the problem space.

The game exists even if the generator never changes.

## 2. Temporal hardness (`clm-th-001`, `internally_verified`, elementary)

**Definition.** Let `X` be a fresh challenge from a fixed distribution of `G`. Let `C_ε(G, H_t)` be the minimum *additional* computational cost for an observer holding history `H_t` to solve `X` with probability at least `ε`.

**Proposition (monotonicity).** If the observer retains its prior knowledge and can ignore new observations at no cost, then

```
C_ε(G, H_{t+1}) ≤ C_ε(G, H_t)
```

**Proof.** At `t+1` the observer can run its optimal strategy from time `t` and ignore the extra information. So the optimal remaining cost cannot be greater. ∎

**Studio check (2026-12-19).** The argument is correct under its stated assumptions. It is also close to definitional: adding options cannot worsen the best option. Its value is as a foundation, not as a result. The assumptions are where real systems differ:
- **Free retention:** storage is not free.
- **Free ignoring:** reading and filtering history costs something.
- **Fixed distribution:** generators re-key, salt and rotate.

**What the proposition does not count:** the cost of *building* `H_t`. A full-lifecycle accounting (as Q-003 requires) charges observation, storage and retrieval. See §5.

**Temporal hardness preservation (definition, proposal).** A system preserves temporal hardness over a security lifetime `L` against observer class `𝒪` if, for every `O ∈ 𝒪` and every `t ≤ L`, `C_ε(G, H_t)` stays above a stated infeasibility threshold. The goal is not to stop every improvement in observer capability, only those that make unauthorized computation feasible within the lifetime.

## 3. Solver vs observer: the learning differential (`clm-th-002`, proposal)

For successive problems `i = 1 … n` in a problem set:

- `C_S(i)`: the solver's remaining cost on problem `i`;
- `C_O(i)`: the observer's remaining cost to solve an *equivalent* problem independently.

Rates of improvement:

```
r_S(i) = log( C_S(i) / C_S(i+1) )
r_O(i) = log( C_O(i) / C_O(i+1) )
```

**Observational learning differential:** `D(i) = r_S(i) − r_O(i)`, and `D_n = Σ_{i=1}^{n−1} D(i)`.

| Regime | Sign of `D(i)` | Meaning |
| :--- | :--- | :--- |
| Observer learns slower | `D > 0` | Solver's relative advantage grows |
| Equal rates | `D = 0` | Relative advantage preserved |
| Observer learns faster | `D < 0` | Observer closes the gap or overtakes |

**Studio notes (added at integration; not in the source conversation):**
1. **`D_n` telescopes:** `D_n = log( C_S(1)/C_S(n) ) − log( C_O(1)/C_O(n) )`. The accumulated differential depends only on the first and last costs. All information about *how* the gap moved (overshoot, reversal, plateaus) lives in the per-step series `D(i)`, not in `D_n`. Report the series, not just the sum.
2. **Zero costs:** `r` is undefined when a cost reaches zero (a cached answer). Experiments need a stated floor, e.g. the cost of a lookup.
3. **"Equivalent problem"** must be defined per experiment: the same instance, the same distribution, or a structurally matched instance. Results are only comparable under the same definition.
4. **Ordering:** there is no universally guaranteed order between `r_S` and `r_O`. It depends on access to information, retained state, compute budgets and problem structure. That is why it is an experimental variable rather than a theorem.

**Desired relationship by system (framing, proposal):**

| System | Desired relationship |
| :--- | :--- |
| Cryptography | Observer learns slowly enough to preserve security |
| Education | Observer approaches the teacher's capabilities |
| Scientific publication | Observer avoids duplicating discovery costs |
| Competitive business | Solver preserves its advantage |
| Open-source intelligence | Observer learns faster through reuse |

Education can deliberately spend energy building observations that let an observer learn *faster* than the original solver did: an intelligence-transfer mechanism. Cryptography constrains that mechanism for unauthorized capabilities.

**Connection to folds (Cycle I).** How much faster can an observer reduce a problem space by consuming a compression of someone else's accumulated experience than by solving the same problems itself? That is measurable as `r_O` with access to a fold versus without. It is a candidate unit for comparing fold efficiency (`clm-cycle1-001` regimes; see `rel-007`).

## 4. Asymmetry, its velocity, and its price (`clm-th-003`, proposal)

Three quantities:
1. **Asymmetry** `A(t)`: the difference in computational capability between participants on a problem distribution, e.g. `log C_O(t) − log C_S(t)`.
2. **Asymmetry velocity** `dA/dt` (or `D(i)` per problem): how fast that difference changes through observation and computation.
3. **Cost of changing asymmetry:** the resources required to accelerate, slow or reverse that velocity, such as teaching materials, salts and re-keying, publication, obfuscation, or infrastructure.

| Domain | Desired outcome for asymmetry |
| :--- | :--- |
| Cryptography | Preserve sufficient computational asymmetry |
| Education | Eliminate the asymmetry between teacher and student |
| Scientific research | Make rediscovery cheaper than discovery |
| Market competition | Establish or maintain a productive advantage |
| Civilization | Reduce the cost of solving shared problems |
| AI alignment | Transfer useful capabilities while preserving necessary boundaries |

The proposal is that these are different settings of one framework. That is a unifying hypothesis, not a demonstrated equivalence.

## 5. Net return on an observation (`clm-th-004`, hypothesis)

If acquiring an observation costs `E`, and it reduces the cost of future problems by `ΔC_i`, its net computational return over a horizon of `n` problems is

```
R_n = Σ_{i=1}^{n} ΔC_i − E
```

This is a candidate measure of the productive value of knowledge under a specified problem distribution and resource model. **Assumptions to make explicit in any use:**
- `ΔC_i` is measured against a stated counterfactual baseline, the strongest matched one, as Cycle I requires.
- `E` and `ΔC_i` are in the same unit, or the conversion is stated.
- The sum is undiscounted. A horizon or discount must be declared, because knowledge decays and distributions drift.
- Storage, retrieval and maintenance of the observation are charged inside `E` or as per-use costs, consistent with Q-003's full-lifecycle accounting.

**"A joule of intelligence"** is valued by how many future joules of computation it eliminates. **Hypothesis, not a definition.** Per [MISSING.md](../../MISSING.md#mis-008), no physical joules have been measured in this program. Until hardware-instrumented runs exist, `R_n` is reported in measured proxy units (tokens, CPU-seconds, wall-clock) and never converted to joules.

## 6. Selective observability: the intelligence–security duality (`clm-th-005`, proposal)

| | Intelligence | Security |
| :--- | :--- | :--- |
| Objective | Expand observability | Restrict observability |
| Computational effect | Reduce residual difficulty | Preserve residual difficulty |
| Economic effect | Reduce future resource needs | Increase resources needed for unauthorized access |
| Temporal objective | Compound knowledge | Resist exploitable accumulation |

**"A joule of security"** is valued by the unauthorized observation it prevents. Prevention can be information-theoretic, or inference made infeasible within an observer's resource budget. Neither objective should be maximized universally. The design goal is **selective observability**: authorized participants accumulate intelligence as cheaply as possible, and unauthorized participants cannot accumulate actionable knowledge.

**Two candidate architecture metrics (proposal):**
- **Intelligence efficiency:** future computational cost saved per unit invested (for authorized participants).
- **Security efficiency:** unauthorized computational cost added per unit invested, or protected information made inaccessible under a stated resource budget.

> *Intelligence makes the future cheaper to compute. Security determines for whom.*

## 7. Related work (checked 2026-12-19 against each work's own abstract or text)

The phenomenon of difficulty falling with accumulated computation is long established in specific settings. Any claim of novelty here must say what a general theory adds beyond them.

- **M. E. Hellman, "A Cryptanalytic Time-Memory Trade-Off," IEEE Trans. Inf. Theory 26(4), 1980.** A large one-time precomputation lowers the online cost of later key searches. Hellman estimated the per-solution cost of breaking DES falling from about $5,000 by exhaustive search to about $10.
- **M. Bellare, T. Ristenpart, S. Tessaro, "Multi-Instance Security and its Application to Password-Based Cryptography," CRYPTO 2012** (ePrint 2012/196). A theory of breaking many instances at once, and the first proof-based support for salting: the defensive form of "temporal hardness preservation."
- **H. Corrigan-Gibbs, D. Kogan, "The Discrete-Logarithm Problem with Preprocessing," EUROCRYPT 2018** (ePrint 2017/1113). For generic algorithms with an S-bit advice string, online time T and success probability ε in a group of prime order N, `ST² = Ω(εN)`. A quantitative answer to "how fast can difficulty fall with stored history" in one setting.
- The source conversation also points to continual leakage resilience. **Not yet checked; to add.**

**Required before any novelty claim:** a related-work section written and reviewed by someone with cryptography background ([MISSING.md](../../MISSING.md) `MIS-010`).

## 8. Cycle II experiment design (proposal)

**Roles:** generator (creates problems) · solver (discovers solutions) · observer (accumulates knowledge).

**Variables:**
1. Structural similarity between successive problems.
2. Observer access to solutions and intermediate computations.
3. Persistence and compression of accumulated knowledge (fold vs flat archive vs none).
4. Compute available to each participant.
5. Cost of changing the generator (re-keying / salting / rotation).

**Measure for every run:**
- the per-step series `C_S(i)`, `C_O(i)`, `D(i)`, with the zero-cost floor stated;
- `R_n` with a full-lifecycle cost receipt (`cost_receipt.schema.json`; `null` for unmeasured);
- whether the future work saved exceeds the cost of learning.

**Falsifiers:**
- **For `clm-th-002`:** if the per-step `D(i)` is not stable under re-runs with the same seeds and access settings, it is not a usable measurement.
- **For `clm-th-004`:** if `R_n` is never positive after full-lifecycle accounting in any tested regime, the "productive value of knowledge" framing gives no guidance in practice. Record the regime in `NEGATIVE_RESULTS.md`.

**Smallest first experiment:** a fixed toy generator (e.g. structured search instances), one solver, and two observers (with and without access to a fold of the solver's history). Report the three curves and `D(i)`.

## 9. What this note does not claim

- It does not claim a new cryptographic theorem, a weakness in any deployed system, or any attack method.
- It does not claim progress on P vs NP. `C(n, t)` adds a history axis to cost accounting. It says nothing about worst-case complexity classes.
- It does not claim that the domain tables (§3, §4) are formally equivalent configurations. That is the hypothesis to test.
- It does not report any physical energy measurement.

## 10. Provenance, attribution and gaps

- **Source:** two conversation excerpts shared by Leo Guinan on 2026-12-19 (the temporal-hardness exchange and the solver/observer/asymmetry exchange). Wording is condensed and edited. The studio notes in §2 and §3 were added at integration and are marked.
- **Attribution (confirmed 2026-12-19, `evt-20261219-th-008`):** the source conversation credits **Steph Macurdy** (@Steph_Curdy on X) with identifying the bridge between the computational and economic research (finite resource allocation across a changing landscape of difficulty) and with the earlier question of how much intelligence one joule is worth. Leo Guinan reports that Steph Macurdy agrees to be named.
- **Public response (2026-12-19, X, replies to Leo Guinan's post of the Temporal Hardness episode; screenshots supplied by Leo, not archived here):** Steph Macurdy restated temporal hardness as cryptography preserving difficulty despite accumulated knowledge that would elsewhere make the next solution cheaper ("So hardness is the gap between the two."), asked whether the video goes a step further, and called it a good asymmetry to focus on, with consequences for optimizing a finite budget of resources in digital space; his own interest is the monetary-system side. This is commentary, not review, and changes no claim's status.
- **Not included:** two images referenced in the source conversation (`IMG_1049.png`, `IMG_1050.png`) were not supplied to the integration step (`MIS-011`, still open for the images).
- **Explainer:** *Future Radio, Season Zero: The Asymmetry* (episode package under `broadcast/episodes/`, when attached).
