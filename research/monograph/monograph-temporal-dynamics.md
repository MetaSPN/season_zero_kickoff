# Temporal Dynamics: Information, Energy and the Economics of Remaining Work

**Consolidated Research Monograph (`v4.0.0`)**  
*Organized around surviving principles, verified limitations, and explicit scope boundaries.*

---

## 1. Foundations

Temporal Dynamics asks a single operational question: *when does preserving, validating, transferring, or abstracting computational history reduce the total remaining cost of maintaining coherence with an evolving environment, after charging every lifecycle cost?*

A Phase 4.0 foundational audit (`validation/results/phase4_0-replication-and-compression.json`) verified that Paper 0's 10 operational primitives form an acyclic dependency DAG (`circular_dependencies_detected=False`) that compresses cleanly into **7 irreducible core primitives** plus **3 derived operational shorthands**:

- **Irreducible Core (7):** `State` (dynamical state space $X$), `Observer` (bounded partial-observation agent), `KnowledgeArtifact` (cached value, certificate, or executable procedure), `Dependency` (dataflow/causal DAG edge), `Uncertainty` (entropy/divergence/epistemic set), `Validation` (independent verification oracle), and `CostLedger` (strictly separated multi-unit resource vector).
- **Derived Operational Shorthands (3):** `EventClock` (Lamport/vector logical clock derived from `State` + `Observer`), `RemainingWork` (conditional cost-to-go derived from `State` + `KnowledgeArtifact` + `CostLedger`), and `Provenance` (derivation lineage DAG derived from `KnowledgeArtifact` + `Dependency`).

**Strict Unit Separation:** Modeled Computational Units (`CU`), wall-clock time (`ms`), process CPU time (`ms`), monetary credits, human time, and physical energy (`J`) are never conflated. **Physical energy remains `unknown`** wherever direct hardware power metering (privileged `powermetrics` / RAPL) is unavailable.

---

## 2. Mathematical Propositions and Amendments

All mathematical results in the program are established consequences of explicit definitions or standard inequalities (Class A: 8 claims), preserved with versioned amendments wherever empirical counterexamples exposed unstated assumptions:

1. **Break-Even Amortization (Prop. 1, `CLM-001`):** For build cost $B$, fresh cost $S$, reuse cost $R < S$, and zero invalidation, deterministic break-even occurs at $n^* = \lfloor B / (S - R) \rfloor + 1$.
2. **Cascade Threshold & Survival Amendment (Prop. 2 + `AMD-2.1`, `CLM-002`):** $\kappa = m_{\text{eff}}(T, \lambda_h)(S - R) / (D_{\text{disc}} + M_{\text{pres}} + \mathbb{E}[f] C_{\text{rec}}) > 1$, where $m_{\text{eff}}(T, \lambda_h) = r(1 - e^{-\lambda_h T})/\lambda_h$ corrects original Prop. 2's optimism bias under warm-up delay and exponential invalidation hazard $\lambda_h$.
3. **Uncertainty Flow Conservation & Churn Pairing (Prop. 3 + `AMD-3.1`, `CLM-003`):** $|V_T^{\text{open}}| = |V_0^{\text{open}}| + N_{\text{new}} + N_{\text{reopen}} - (N_{\text{ok}} + N_{\text{false}} + N_{\text{aband}})$, paired with reopening churn $\rho_{\text{reopen}} = N_{\text{reopen}} / \max(1, N_{\text{new}})$.
4. **Routing Value Bound (`CLM-011A`):** $V_{\text{route}}(q) = \sum_i p_i R_i(q) - \min_i R_i(q) \ge 0$, identically $0$ on homogeneous worker networks.
5. **Observational Non-Identifiability (Props. 9–11, `CLM-022`):** If $\Pi_O(h_1) = \Pi_O(h_2)$ while $f(h_1) \neq f(h_2)$, exact recovery of $f$ from $\Pi_O$ alone is impossible; refinement projections form a partial order and forgetful-morphism category `Obs`.
6. **Counterfactual Partial Identification & Conservative Attribution (Props. 12–14, `CLM-025`):** Factual traces do not point-identify counterfactual avoided work; conservative lower bounds certify positive surplus with $0\%$ overclaim rate, and multi-contributor attribution must obey $\sum_i \phi_i \le \Delta C_{\text{joint}}$.
7. **Viability vs. Expected Value & Reachability (Props. 15–18, `CLM-029`, `CLM-031`):** Positive expected return does not guarantee observer survival when viable horizon $T_{\text{viable}} < T_{\text{payoff}}$; observer-relative opportunity sets form a 7-level nested hierarchy separating capability, awareness, and financing.

---

## 3. Historical Computational Advantage

Preserved computation reduces remaining work when structural recurrence outpaces lifecycle overhead:
- **Latent Dependency Cascades (`CLM-004`):** Active discovery beats fresh, memoization, and explicit incremental baselines in structured latent workloads (`20/20` paired seeds, $d=19.37$, cleanroom replicated), while failing cleanly under high discovery overhead ($\kappa=0.57$) and unstructured noise ($\kappa=0.08$).
- **Specialized Routing & External SAT (`CLM-011B`, `CLM-012`):** Knowledge-aware routing cuts cost `-41.3%` in specialized pools (`20/20` seeds, $d=10.68$) while losing in homogeneous pools ($V_{\text{route}}=0$). Validated assignment reuse accelerates external C++ CaDiCaL 3.1.0 by `8.42x` interleaved median wall-clock on structured Graph 3-Coloring (`37.3 -> 4.4 ms`, `0` $O_2$ failures; random SAT `0.98x`), with the explicit caveat that subprocess launch overhead (~2.84 ms/call) amplifies wall-clock gains and in-process C++ FFI testing remains open.
- **Real Codebase Caching (`CLM-019`):** Content-hash persistent memory achieves `4.56x` wall-clock speedup on a 50-file Python AST corpus (`100%` identical outputs), degrading to `0.98x` at `100%` churn.

---

## 4. Observability and Causal Identifiability

Across 53,603 live `pequalnp-proofs` commits (`CLM-020`), L2 file churn (`0.0036`) concealed `6.29M` L3 duplicate proof-body occurrences, `6` clusters dissolved into legitimate tactic reuse at L4 theorem context, and static L2–L4 artifacts confirmed `0` avoidable waste without L5 causal execution traces. In expensive-trace regimes (`CLM-023`), Value-of-Information adaptive observation cut query cost `64.22%` (`17.89` vs `50.0 CU`, `0%` false certainty), whereas exhaustive tracing won in low-cost dense regimes (`7.4` vs `12.72 CU`). An 8-fault recoverability suite (`CLM-024`) confirmed that SHA-256 integrity, semantic validity, and scientific recoverability are operationally distinct.

---

## 5. Counterfactual Accounting

Naive counterfactual baselines inflate avoided-work claims by `3.214x` relative to `best_known_feasible` baselines (`CLM-026`). Paired controlled-randomness replay cuts held-out MAE (`0.70` vs `9.46 CU`), Shapley/conservative capping eliminates `+95.0 CU` naive double-counting, and paired real AST caching achieves `5.703x` wall-clock speedup (`100%` identical outputs), while certification consumes surplus in `7/20` low-recurrence cells.

---

## 6. Knowledge Survival and Viability

Representation survival, validity survival, and economic survival are distinct ordered axes (`CLM-027`). Provenance-deduplicated accumulators eliminate common-source cascade overconfidence (`0%` vs `100%` raw), yet independent recurrence alone remains vulnerable to shared systematic measurement errors (`100%` fooled vs `0%` under controlled intervention). Under severe financing constraints (`CLM-028`, `CLM-030`, `CLM-032`), exclusively retrospective rewards reduce participation (`29%`); staged financing recovers unrealized surplus (`360.2` vs `256.6 CU`), diversified optionality improves correlated-shock resilience (`+111.3` vs `-107.4 CU`), and financing + discoverability exhibit `+285.0 CU` superadditive complementarity — while simple self-financing and direct execution dominate cheap, short-lived, high-admin regimes.

---

## 7. Conditional Institutional Architecture

Integrating all validated mechanisms into a mandatory full stack **failed** (`CLM-033`, `H2.0.1=False`): full-stack `H` (`2319.8 CU`) lost to conventional caching `B` (`2053.3 CU`) because non-binding governance/financing overhead erased execution savings, and `certification + governance` interacted destructively (`-28.0 CU`, `CLM-034`). Retaining all 11 mechanisms as latent modules and activating only interaction-compatible, currently binding subsets via an Institutional Compiler (`CLM-035`, `1867.7 CU`) recovered the lost surplus in switching regimes (cleanroom replicated `10/10`), while lightweight fixed `E` remained optimal in stationary benign and rapid whipsaw regimes.

---

## 8. Multi-Clock Coordination

Decoupling 7 operational clocks (`CLM-036`) allows multi-timescale control (`1310.5 CU`) to beat synchronized periodic (`1200.9 CU`) and every-change (`1029.3 CU`) policies. Event-driven observation cuts irrelevant-noise reassessments (`1.0` vs `48.0`, cleanroom `10/10`), explicit recursive planning/meta-planning accounting reduces forecast MAE by `89.97%`, and the preparedness bound $\tau_{\text{detect}} + \tau_{\text{activate}} + \tau_{\text{respond}} \le W_{\text{avail}}$ partitions when latent activation, active reserves, or robust fixed policies minimize lifecycle cost.

---

## 9. Learning, Transfer, Abstraction and Discovery

- **Selective Instrumentation & Warm-Up (`CLM-037`, `CLM-038`):** Selective instrumentation matches bare CAS overhead (`89.4` vs `90.5 ms`), warm-up bounded exploration retires premature tick-0 bypass (`230.0` vs `603.2 CU`), and dependency-aware resumption achieves `100%` accuracy at `724.6x` speedup over full revalidation.
- **Cross-Observer Transfer (`CLM-039`):** Portable JSON bundles achieve `49.39x` speedup on related Observer 2 (`37.08 -> 0.75 ms`, `100%` identical outputs) and amortize discovery across recipients (break-even `N=4`), while Shared CAS beats adaptive transfer on exact-match regimes.
- **Structural Abstraction (`CLM-040`):** Reusable procedures achieve `1.527x` speedup on unseen held-out Python AST files with `0` CAS hits; breadth follows an inverted-U (`+123.0 CU` broad structural vs `+8.0 CU` universal); completed answers achieve `100%` reproduction yet `0%` unseen discovery.
- **Grammar-Guided Autonomous Discovery (`CLM-041`):** Starting from an explicit empty target inventory, trace mining dynamically synthesized an executable `ast.NodeVisitor` (`3.429x` vs fresh multipass, `100%` identical outputs) and cut unseen-structure cost (`617.8` vs `1154.0 CU`), while depth-capped recursive discovery (`+290.0 CU`) cut second-order discovery cost `55.0%` and beat exhaustive search (`-55.0 CU`) before turning negative at depth 4 (`-86.0 CU`). **Phase 4.0 Discovery Independence Audit:** Every real workload relied on a designer-supplied synthesis grammar or transformation family (`ast.NodeVisitor`, regex fusion, CDCL `phase_hint`, trigram macro); thus Phase 3.4 demonstrates *grammar-guided autonomous pattern discovery and runtime procedure construction*, not open-ended algorithmic invention.

---

## 10. Operational Validation (Phase 4.0 Audit)

- **Minimum Sufficient Runtime (`temporal_dynamics/minimal_runtime.py`):** Reduced to `59` LOC with `0` external dependencies and SHA-256 snapshot recoverability (`100%` identical AST outputs). On 10 repo files × 3 rounds: Bare `71.60 ms`, Strong Conv Cache `24.22 ms`, Minimal Runtime `24.56 ms`, +Instrumentation `24.28 ms`; enabling `+Discovery` with `warmup_window=8 < 10` reproduced premature cold-start bypass (`73.24 ms`), confirming that discovery gating must remain a latent module tuned to working-set scale.
- **Independent 20-Seed Replication (Zero Prior Simulator Coupling, Hidden Labels Stripped):** Confirmed all 3 preregistered checks: structured adaptive beats fresh (`+787.85 CU`, $d=166.52$), high-churn fresh beats adaptive (`-13.60 CU`), and stationary conventional cache beats instrumented (`+40.00 CU`).
- **Aggregated Statistical Audit:** 250× batch aggregation separated the agent macro benchmark (`3.674` vs `1.862 ms`), while Holm-Bonferroni confirmed 4/5 core effects survive and `CLM-014` (`p=0.054`) remains retired.
- **Prospective Prediction Challenge (12 Unseen Scenarios, SHA-256 Locked Before Outcomes):** Temporal Dynamics (`100%` winner accuracy, Brier `0.0896`, regret + prediction cost `30.0 CU`) outperformed Conventional Threshold (`75.0%`, `267.0 CU`) and Simple Empirical Rule (`66.7%`, `463.47 CU`).
- **Physical Measurement Probe:** Wall `1.285 ms`, CPU `1.284 ms`, logging overhead `0.199 ms`, Peak RSS `36.47 MB`, Physical Energy = `unknown` (unprivileged macOS sandbox; zero proxy substitution).

---

## 11. Negative Results and Retired Claims (Class E — Preserved Intact)

All 6 falsified or retired claims remain permanently preserved in `validation/claim_registry.yaml`:
1. `CLM-008`: Exhaustive pairwise discovery lost to Bayesian/incremental baselines on bits/CU (EXP-011 H3).
2. `CLM-013B-H6`: Pure-Python degree-histogram canonicalization failed (`0/12` profitable cells) against C++ CaDiCaL 3.1.0.
3. `CLM-014`: EXP-014 Task 5 exchange gap failed 20-seed paired testing and Holm-Bonferroni (`p=0.054`).
4. `CLM-018`: Composite churn-velocity predictor tied simple edit frequency (`45.0%` P@20) on 53,603 Git commits and was retired.
5. `CLM-021`: Survival-adjusted adaptive preservation lagged unconditional caching on fast Python AST at 100% churn (`710.0` vs `698.3 ms`).
6. `CLM-033`: Full-stack integrated cybernetic economy `H` lost to conventional caching `B` on persistent structured workloads (`2319.8` vs `2053.3 CU`).

---

## 12. Established Research Connections and Final A–E Classification

An audit across 16 established fields (`validation/results/phase4_0-replication-and-compression.json`) found that **12 fields** directly reproduce established results (incremental/self-adjusting computation, amortized analysis, CAS/memoization, SyGuS/PGO, online learning, algorithm selection, VOI, event-driven systems, adaptive control, Lamport clocks) and **4 fields** provide useful cross-domain synthesis (partial identification for avoided-work certification, bounded optimality + multi-clock recursive accounting, structural transfer gating, and Coase/Ostrom transaction-cost conditional institutions), with **0 claims of novelty from renamed terminology**.

Across all **43 audited claims**: **Class A** (Established mathematics in operational synthesis) = `8`; **Class B** (Established mechanisms with replicated measurements) = `13`; **Class C** (Potentially distinctive predictive/architectural synthesis) = `9`; **Class D** (Insufficiently validated conjecture) = `7`; **Class E** (Retired/falsified) = `6`.

---

## 13. Unresolved Questions and Explicit Scope Boundaries

- **Unresolved:** Direct physical joule measurement on privileged hardware (`CLM-016`); in-process C++ FFI SAT reuse without subprocess launch amortization; external cleanroom execution of `REP-01`..`REP-10` by independent researchers; universal cross-domain uncertainty geometry (`CLM-017`).
- **Explicit Non-Claims:** This program makes **no claim** of human-like understanding, consciousness, human psychological or societal inference, human educational outcomes, universal generalization, indefinite recursive self-improvement, or resolution of $P$ versus $NP$.
