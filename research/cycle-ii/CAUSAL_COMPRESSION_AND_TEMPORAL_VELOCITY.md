# Causal Compression and Temporal Velocity

**Research note · Cycle II, layer 2 · Draft 0.1 · 2026-12-19**
**Owner:** Leo Guinan · **Drafted:** in conversation with an AI assistant (2026-12-19, continuing the conversation behind layer 1; exact times not recorded) · **Integrated into the ledger:** Claude, in the Future Radio studio (2026-12-19T20:40Z)
**Builds on:** [Temporal Hardness and the Economics of Asymmetry](TEMPORAL_HARDNESS_AND_ASYMMETRY.md) (layer 1, merged in `d4b03d1`). Layer 1 is not changed by this note.
**Status:** every claim here is `proposal` or `hypothesis`, `unreviewed`. Nothing has been formalized past the definitions below, and nothing has been measured. No physical energy has been metered (`MIS-008`); no protocol has been built or analysed for security; independent cryptographic review is still outstanding (`MIS-010`).
**Ledger:** `clm-cc-001` … `clm-cc-009`; events `evt-20261219-cc-001` … `evt-20261219-cc-013`; relationships `rel-008` … `rel-012`. Open questions: **Q-003**, **Q-004**, **Q-005**, **Q-006**. Gaps: `MIS-012`, `MIS-013`.

---

## 0. The one-paragraph version

Layer 1 measured how difficulty changes for an observer with a history. This layer asks what that history is worth to someone trying to reach a goal. Picture the possible states of a system as a map, where the cost of a route depends on what the traveller remembers. **Intelligence finds shorter routes. Security closes routes to the wrong travellers. Collaboration hands one traveller's shortcuts to another.** Seen from outside, a route that skips most of its own history looks like magic. The proposals below turn that picture into quantities: the effective distance to a goal, the speed at which an observer closes it, and how much discovery time an artifact saves.

| Concept | Research question | Claim |
| :--- | :--- | :--- |
| Timespace geometry | How does accumulated memory change the cost of reaching a future state? | `clm-cc-001` |
| Folds (collaboration) | When does handing over a discovery save more than it costs? | `clm-cc-002` |
| Accountable work | Can authorized computational reuse be told apart from a security violation? | `clm-cc-003` |
| Collective error correction | When does coordination save more energy than it costs? | `clm-cc-004` |
| Solver compilation | When can expensive solvers produce stable, cheap executable artifacts? | `clm-cc-005` |
| Temporal velocity | How quickly is an observer reducing its remaining distance to a goal? | `clm-cc-006` |
| Causal compression | How much independent discovery time does an artifact eliminate? | `clm-cc-007` |
| Intelligence reproduction | How well can participants teach others to make new capabilities on their own? | `clm-cc-008` |
| Public goals as experiments | Can a person's goals be run as preregistered, observable experiments? | `clm-cc-009` |

---

## 1. Working vocabulary (framing, not physics)

The source conversation proposes an organizing vocabulary. It is recorded here as vocabulary for this program, **not as a physical claim**.

| Term | Proposed meaning in this program |
| :--- | :--- |
| Matter | Information embodied in spacetime |
| Memory | Information preserved in *timespace*: kept accessible to observers across time |
| Energy | The conserved quantity associated with physical state transformations |
| Computation | Transforming information |
| Communication | Moving information between observers |
| Intelligence | Reducing the energy needed for future transformations |
| Security | Constraining which transformations are accessible to whom |
| Coordination | Directing information toward a shared future |

*Spacetime* describes where and when events occur. *Timespace*, as used here, describes how events stay accessible to observers through preserved information and causal links.

**Kept distinct on purpose.** Energy and information are not interchangeable physical quantities. Physical operations that move, transform or erase information do require energy. Landauer's principle ties a minimum heat cost to logically irreversible operations such as erasure (R. Landauer, "Irreversibility and Heat Generation in the Computing Process," *IBM J. Res. Dev.* 5(3), 1961). Global energy conservation also needs suitable conditions in general relativity. This program treats conservation as an **accounting rule inside bounded computational systems**, not as a cosmological statement.

The guiding principle carried over from Leo Guinan's earlier work is: *energy in must increase agency over time*. The candidate measure of agency is the set of futures an observer can reach within a finite resource budget (§2).

## 2. Timespace geometry (`clm-cc-001`, proposal)

**Model.** A directed graph:
- **nodes** are joint states `s = (W, M_O)`: the external state of the world `W` together with observer `O`'s accumulated memory `M_O`;
- **edges** are possible transformations. A transformation can change the world, the memory, or both;
- **edge weights** `w(e)` are the resources needed to perform the transformation from that joint state.

Memory sits in the node, not only in the weights, because it can change *during* a journey as well as before it. Memory changes the weights an observer faces from then on. Intelligence is the discovery of cheaper paths. Security removes paths for particular observers.

**Definitions.**
- *Effective distance:* `d_O(s, s*) = min over paths p from s to s* of Σ_{e∈p} w_O(e)`.
- *Reachable set within budget B:* `R_O(s, B) = { s' : d_O(s, s') ≤ B }`.
- *Temporal sovereignty*, as proposed: an observer's ability to expand `R_O(s, B)` by accumulating, preserving and applying information, with `B` held fixed.

The goal is usually a set of joint states `S* = { (W*, M) : any M }`. It is defined by the world, not by what the observer happens to remember on arrival.

Two observers can share a physical place and moment and still face very different `d_O` to the same goal, because their memories differ.

**Why memory belongs in the state.** Once memory is part of the node, a path that is longer in world terms can be the cheapest path overall. An early detour that only adds to `M_O` can lower the weights of everything after it. Learning becomes a move on the map rather than something that happens off it, so exploration and option value can be costed on the same graph. This is the same move as treating an information or belief state as the state, as in POMDPs, dual control and value-of-information analysis. That prior work belongs in the `MIS-012` review.

**Hypothesis.** Intelligence changes the effective geometry of timespace (the weights faced from a given `(W, M_O)`) without violating conservation in spacetime. No energy is created. What changes is how much is needed to reach a given state.

**Worked illustration (arithmetic, not a measurement).** Spend 100 J discovering a shortcut that saves 10 J per execution. Over 1,000 executions the avoided computation is 10,000 J, so the net saving is 9,900 J. This is layer 1's `R_n = Σ ΔC_i − E` with `n = 1,000`, `ΔC_i = 10 J` and `E = 100 J`. Like `R_n`, it leaves out storage, upkeep and error costs, which Cycle I showed can reverse the sign (§6).

## 3. Folds: collaboration compresses time (`clm-cc-002`, proposal)

Communicating a discovery lets another observer reach a state without retracing the history that produced it. The program calls that a **fold**. The proposal names three mechanisms of temporal compression:

| Mechanism | Avoids |
| :--- | :--- |
| Parallelization | Exploring possible futures one at a time |
| Memory | Repeating one's own past computation |
| Communication | Repeating another observer's past computation |

Collaboration combines all three. Physical time is not accelerated. What shrinks is the elapsed time and resources needed to reach a desired state.

**Candidate measure of a fold's net value** for one recipient:

`F = T_rediscovery − (T_communicate + T_understand + T_apply)`.

A fold is worth making when `Σ F` over its recipients exceeds the cost of producing it.

**Constraint already on the record.** Cycle I found a relational Fold losing to a flat archive (`NEG-021`): −3.08% V/E at 5× archival cost. Relational overhead paid off only under departure, corruption or novel demand. A static Fold also amplified false-accept and false-reject rates to 14–16% (`NEG-017`). Folds are not free, and their value is conditional.

## 4. Accountable work (`clm-cc-003`, proposal)

**Proposed protocol design principle: conservation of accountable work.** Every accepted state transition must be justified by one of three things: newly performed work; authorized reuse of previously established work; or another explicitly permitted form of evidence.

**Illustration.** A protocol requires 100 units of accountable work. The units are protocol work credits, not joules.

| Transition | New work | Recognized prior work | Outcome |
| :--- | ---: | ---: | :--- |
| Independent computation | 100 | 0 | Valid |
| Authorized fold | 20 | 80 | Valid |
| Unexplained bypass | 20 | 0 | **Investigate** |

An authorized shortcut is accumulated intelligence. An unauthorized one may be a security vulnerability.

The proposed mechanisms are proof of work, which sets a probabilistic cost for admission to an agreed state, and *hashference*, which preserves references to earlier information and computation so authorized work can be reused. Gitwood would supply provenance for which earlier work a participant is drawing on. Both appear in this corpus already: Gitwood in [Cycle I](../cycle-i/THE_ECONOMICS_OF_ACCUMULATED_INTELLIGENCE.md) and `CH-008`, and hashference artifacts under `PRG-08` in [CORPUS_INDEX.md](../../CORPUS_INDEX.md). Neither is specified or tested here.

**Caveats the proposal itself requires:**
- Hash-based proof of work sets an *expected* cost, not an exact amount of energy. A participant can legitimately get lucky.
- A hash commits to information. It does not establish the information's truth, its authorization or its production cost.
- An unexpected reduction in work should trigger **verification**, not a presumption of malice.

**Prior work.** C. Dwork and M. Naor, "Pricing via Processing or Combatting Junk Mail," CRYPTO '92 (LNCS 740). Their pricing functions impose computational cost on access to a shared resource. They also define a *pricing function with a shortcut*, similar to a trapdoor, which lets an authority grant cheap bulk access. That is the "authorized fold" row above, in 1992. Any novelty claim must say what this proposal adds: provenance-backed reuse of prior work rather than a single authority's trapdoor.

## 5. Collective error correction (`clm-cc-004`, proposal)

A single observer has to spend resources finding out whether its model of reality is right. A coordinated network can compare independent observations before committing resources to action. The proposal distinguishes two directions:
- **Feedforward:** share accumulated knowledge, so others avoid repeating successes.
- **Feedback:** share independent observations, so others avoid repeating mistakes.

**Objective:** `min ( E_computation + E_coordination + E[E_error] )`.

Coordination is productive only when its cost is less than the computation and expected error costs it prevents, so the optimum is not maximum coordination. On this framing, trust lowers coordination cost, and independent verification keeps trust from becoming a source of uncorrected error.

**Independence is the load-bearing assumption.** If every sensor depends on the same solver, the network can converge on the same error, and agreement alone is not evidence of correctness. This is the reason for the sensor–solver separation in Cycle I. Its classical analogue is the independence condition in Condorcet's jury theorem (1785).

**Evidence on the record, both ways:**
- *Indirect support:* `clm-s0-001`. A heterogeneous collective reached 5/5 valid tasks at 0.078 credits, against 4/5 at 1.183 credits for the best single model. That is a 5-task benchmark.
- *Boundaries:* blind sensor relevance lost money under sparse or expensive sensor pools (`NEG-004`), and a synergy gate kept uneconomical sensor groups (`NEG-005`). "Sensors are cheap and plentiful" is a premise to test, not a given.

## 6. Solver compilation (`clm-cc-005`, hypothesis)

**Proposed lifecycle:**
1. Plentiful, simple sensors gather independent observations.
2. A powerful solver finds structure in them.
3. The structure is compiled into a specialized artifact.
4. The artifact handles recurring problems cheaply.
5. Novel observations and unresolved uncertainty escalate back to a more capable solver.

The artifact need not be a model. It can be a formula, a deterministic algorithm, a lookup table, a decision tree, a verified service or a small specialized network. On this view a large model is a *factory* for smaller solvers rather than a permanent dependency. Its key metric is how much capability it leaves behind, not how capable it is. As a domain becomes understood, its workload should migrate down to cheaper, more stable, more observable solvers. The source calls this the "post-dinosaur" architecture. The claim is about where recurring work runs. It does **not** say that large models stop being needed: they stay at the frontier of unresolved uncertainty.

**Break-even condition.** An artifact is worth producing only if its future savings exceed the cost of discovery, compression, validation, maintenance and error correction. Arbitrary information cannot always be compressed losslessly: an artifact has to keep what is relevant to the decisions it serves and keep an escalation path for when it fails.

**Prior work.**
- C. Buciluă, R. Caruana, A. Niculescu-Mizil, "Model Compression," KDD 2006.
- G. Hinton, O. Vinyals, J. Dean, "Distilling the Knowledge in a Neural Network," arXiv:1503.02531 (2015): transfers an ensemble's knowledge into a single, more deployable model.
- S. Gershman, N. Goodman, "Amortized Inference in Probabilistic Reasoning," CogSci 2014: reusing past inference to cut the cost of new queries.

What this proposal adds is extending compilation from a model to the economic architecture of a network. That is the part to test.

**Boundaries already on the record (Cycle I):**
- `NEG-002`: online per-step metareasoning costs more than the residual solver savings. The Cycle I lesson was to amortize structural compilation instead.
- `NEG-003`: blind structural compilation needs a multi-episode lifetime `L* ∈ {2, 3, 5}` to break even, so one-shot tasks lose money.
- `NEG-022`: under 85% out-of-distribution novelty, a live model beats a frozen-node network by 3.30×. Without an escalation path, compiled artifacts fail under novelty.
- `NEG-006`: transfer across problem families is asymmetric and can be negative.
- `NEG-032`: identical launcher hash, policy and limits produced opposite verdicts. Reuse keyed on coordinates alone does not predict outcomes.

## 7. Temporal velocity (`clm-cc-006`, proposal)

When producing artifacts approaches zero marginal cost, *direction* becomes the scarce resource. The question changes from "how much can you produce?" to "how fast are you moving toward your goals?"

**Definition.** Let `L_t` be an observer's estimated remaining cost to reach its goal at time `t`. Then:

`v = (L_t − L_{t+Δt}) / Δt`.

*Notation:* the source conversation writes `D_t`. It is renamed `L_t` here because `D` is already layer 1's learning differential `D(i)`.

| Production economy | Intelligence economy (as proposed) |
| :--- | :--- |
| Output per hour | Progress per hour |
| Assets accumulated | Capabilities accumulated |
| Labor productivity | Temporal velocity |
| Cost of production | Cost of reaching a desired future |

**Separate progress from re-estimation.** `v` can rise because the observer moved closer, or because it discovered that the goal was closer than estimated. Both are valuable, but they are different things, and a credible scoreboard reports them separately. Write the estimate as a function `L̂_t(W)` of the current state, with the estimator as it stood at `t`. Then, exactly:

`L̂_t(W_t) − L̂_{t+Δt}(W_{t+Δt}) = [ L̂_t(W_t) − L̂_t(W_{t+Δt}) ] + [ L̂_t(W_{t+Δt}) − L̂_{t+Δt}(W_{t+Δt}) ]`

- The first bracket is **progress** (`v_move · Δt`): how far the observer moved, scored with the estimator it already had.
- The second bracket is **re-estimation** (`v_learn · Δt`): how much the estimate itself changed at the new position, through discovery, better information or correction.
- `v = v_move + v_learn`. Each part can be negative: a move can go backwards, and learning can reveal the goal to be further away.

**Conditions for this to be a measurement rather than a story:**
- `L_t` is an *estimate*, so `v` is only as good as the estimator. The estimator has to be declared before the measurement starts, and any revision has to be logged.
- A changed goal changes `L`. Goal revisions are events, not progress.
- `v` can be negative. Discoveries that reveal a goal is further away count against it.
- Any published target can be gamed (Goodhart). Independent sensors (§5) are what keep `v` honest.

## 8. Causal compression (`clm-cc-007`, proposal)

The source's slogan is *magic is what causal compression looks like from outside the fold*: an observer sees an intention and its result, but not the causal history connecting them.

**Candidate measure:** `M = T_independent discovery / T_artifact-assisted execution`, for equivalent outcomes under comparable conditions.

*Illustration:* an artifact that does in 1 second what would otherwise take a year of independent work has `M ≈ 31,536,000` (365 × 86,400).

**Folding versus clipping.** Both look magical from the surface.

| | Intermediate history | Can the result be investigated, verified, repaired, extended? |
| :--- | :--- | :--- |
| **Clipping** | Discarded or disconnected | No |
| **Folding** | Preserved and potentially accessible, without the observer having to live through it | Yes |

Recoverable causal provenance (Gitwood, hashference) is what would make a fold auditable.

`M` is a per-use ratio. It does **not** charge for making the artifact, so the net value still needs §3's accounting or layer 1's `R_n`. Before `M` can be computed, "equivalent outcome" and "comparable conditions" must be fixed per experiment. Leo Guinan's draft *The Return of Magic* (Sept 2026, not in this repository) treats magic as causal compression at greater length.

## 9. Intelligence reproduction (`clm-cc-008`, proposal)

| Role | Capability |
| :--- | :--- |
| Apprentice | Uses existing artifacts |
| Wizard | Creates artifacts that compress time |
| Master wizard | Creates factories that produce artifacts |
| Teacher | Enables others to build their own factories |

Each level moves further upstream in producing capability. The proposed measure of mastery is **how much capability keeps growing in others without the teacher's continued presence**. The source's model is the Renaissance *bottega*, run at internet speed. Its summary: a wizard leaves behind spells; a teacher leaves behind wizards.

This links to Q-005 (verified capability growth and voluntary time reclamation).

**Experimental definition (E6, §11).** A capability has *reproduced* when a recipient, without access to the original teacher or solver, makes a new artifact that passes a held-out acceptance test the teacher's artifacts were never run on. Reproduction is *persistent* when the recipient's own students do the same, again without access to earlier generations. Measured per generation `g`:
- the reproduction rate `ρ_g`: the share of recipients who pass;
- the transfer cost `κ_g`: teaching time and compute, charged to the generation that pays it;
- the artifact quality `q_g` on the held-out test.

A teacher's net contribution is capability that keeps appearing at `g ≥ 2`, net of all transfer costs.

## 10. Public goals as preregistered experiments (`clm-cc-009`, proposal)

The proposal is to run a person's public goals as **preregistered experiments in temporal compression**, not as promises of outcomes. For each goal, record:
1. the starting position;
2. the desired future;
3. the resources available;
4. the predicted path, with the `L_t` estimator (§7);
5. the observed rate of progress `v`;
6. the discoveries that change the path;
7. the failures and their costs.

What looks like an overnight arrival from the outside is the result of years of accumulated work. This protocol makes that history observable instead of hiding it. MetaSPN's framing is that the audience gets more capable by watching. The source puts it as a competition for "how far you can travel through timespace with the resources you have," not for the most resources.

**Not preregistered here.** The source conversation names candidate goals as examples: a $1 million revenue target, a million views, a 24/7 broadcasting system, and the first Bottega Bodega. None of them is preregistered by this note. Preregistration needs Leo Guinan's own statement of each item above (`MIS-013`). The Bottega Bodega target already in the ledger is `clm-launch-s0-001` (provisional, by 2027-03-31).

## 11. Proposed experiments and falsifiers

| # | Experiment | Measures | Falsified (for that setting) if |
| :--- | :--- | :--- | :--- |
| E1 | Toy joint-state graph; observers with and without a memory of prior paths; include learning-only detours | `d_O`, `R_O(B)`; how often the cheapest path takes a detour that only adds memory | Memory leaves effective distance unchanged once its own upkeep is charged, or learning-only detours never pay |
| E2 | Simulated accountable-work protocol with authorized folds, lucky honest work, and bypasses | Flag precision and recall | Honest variance in proof-of-work luck cannot be told apart from bypasses at a usable false-flag rate |
| E3 | k independent sensors vs k sensors sharing one solver | Total `E_computation + E_coordination + E[E_error]` | Correlated sensors do no worse than independent ones |
| E4 | Large solver compiles an artifact with an escalation path; vary lifetime and novelty | Net savings vs `L*` (`NEG-003`) and novelty (`NEG-022`) | No lifetime or novelty level where the artifact plus escalation beats calling the large solver every time |
| E5 | Leo Guinan's preregistered goals (`MIS-013`) | `v = v_move + v_learn` over time, with estimator revisions logged | Not a falsification test. It is an observational record, and is reported as one |
| E6 | Generational teaching chain: a teacher trains generation 1; each generation then teaches the next with no access to earlier generations, the teacher or the original solver | `ρ_g`, `κ_g`, `q_g` for `g = 1, 2, 3…` on held-out acceptance tests | Capability does not survive past `g = 1`, or survives only at a transfer cost above independent rediscovery |

Every experiment reports its losing branches and charges for storage, upkeep and coordination, as in Cycle I. Energy is reported in tokens, seconds and dollars until a meter is attached (`MIS-008`, Q-006).

## 12. What this note does not claim

- No new physics. The timespace vocabulary is a modelling convention, and conservation is used only as an accounting rule.
- No protocol, security proof or attack. The accountable-work table is an illustration.
- No measured energy, velocity or compression factor. All numbers in this note are arithmetic illustrations.
- No claim that large models are unnecessary. §6 is about where recurring work runs.
- No preregistered goal (§10).
- Novelty is unreviewed. Model compression and distillation, amortized inference, pricing-via-processing shortcuts and jury-theorem independence all predate this note (`MIS-012`).

## 13. Provenance, attribution and gaps

- **Refinements at review (2026-12-19, about 15:22 EST):** three changes came from an independent AI-assisted review of PR #2 that Leo Guinan shared: joint states `(W, M_O)` in §2, the split of velocity into progress and re-estimation in §7, and the generational experiment E6 in §§9 and 11. The review also corrected the wording of `COR-006`.
- **Source:** a conversation excerpt shared by Leo Guinan on 2026-12-19 at about 15:10 EST. It continues the conversation behind layer 1, starting after "Security determines for whom." Wording here is condensed and edited. The notation change (§7), the link from §2's illustration to `R_n`, the Cycle I boundaries (§§3, 5, 6) and the prior work were added at integration.
- **Prior work checked 2026-12-19 against each source's own page:** Landauer (1961), Dwork and Naor (CRYPTO '92), Hinton, Vinyals and Dean (arXiv:1503.02531), Gershman and Goodman (CogSci 2014). Buciluă et al. (KDD 2006) is cited as Hinton et al. cite it. The conversation also cited sources on Bitcoin's proof of work and on energy conservation in general relativity; those were not re-checked.
- **Attribution:** layer 1 credits Steph Macurdy (@Steph_Curdy) with the bridge between the computational and economic research. That credit carries forward. No new collaborator is named in this excerpt.
- **Gaps:**
  - `MIS-012`: related-work review for this layer.
  - `MIS-013`: preregistration of public goals.
  - Still open from before: `MIS-008` (no physical energy meter), `MIS-010` (cryptographic review), `MIS-011` (images).
