# Cycle I Research Corpus Consolidation (SSX-001A → TSX-021)

**Status:** FROZEN (Cycle I Complete — No `TSX-022` launched; transitioning to publication, adversarial replication, and real-world pilot)  
**Verification Date:** 2026-12-18  
**Manifest Integrity:** 35/35 sub-experiment `SHA256SUMS` + 23/23 Phase I `MANIFEST.sha256` files verified `OK` (`0` mismatches).

---

## 1. Master Experiment Ledger

| Track | Experiment | Core Mechanism Tested | Primary Outcome | Preserved Negative / Boundary Finding |
| :--- | :--- | :--- | :--- | :--- |
| **Phase I** | `SSX-001A`, `002A`, `003A` | Task separation, adaptive sensing, SAT reuse | G0 PASS | Negative architecture-specific SAT economics. |
| **Phase II** | `SSX-003B1` | Zero-answer-info observation & online metareasoning | G0 PASS | **G2 NEGATIVE:** Online per-step lookahead cost exceeds solver savings. |
| **Phase II** | `SSX-003B2` | Amortized blind structural compilation & local invalidation | G0/G2 PASS | Local churn `+69.0%`; requires multi-episode lifetime $L^* \in \{2,3,5\}$. |
| **Phase II** | `SSX-003C1` | Blind empirical sensor relevance & Folder preservation | G0 PASS, G2 QUALIFIED | Losses under sparse/expensive pools; `C1c` CI crosses zero (`UNRESOLVED`). |
| **Phase II** | `SSX-003C2` | Compositional XOR synergy ($\Gamma > 0$) & bidirectional search | G0 PASS, G2 SCOPED | **`D8` failure:** YES-conditioned gate retained uneconomical groups. |
| **Phase II** | `SSX-003C3` | Cross-family transfer (SAT, Coloring, Scheduling, Routing) + `v2` gate | G0 PASS | Asymmetric transfer matrix; negative transfer on `E8`; blind mapping costs matter. |
| **Next Rd** | `SSX-003C4` | Nonstationary drift & selective forgetting (`F0`–`F7`) | G0 PASS, G2 SCOPED (`F4`) | **NEGATIVE** on `F0`–`F3`, `F5`–`F7`; selective invalidation only pays under cost/availability drift (`F4`). |
| **Next Rd** | `FNI-001A`, `001B` | Strict Track E frozen-node edge-only Boolean synthesis | G0/G1 PASS | **G2-N NEGATIVE** (`001A`) / **UNRESOLVED** (`001B`) vs. warm modular synthesis. |
| **Next Rd** | `TTT-001` | Certified structural threshold & finite $C(n,t)$ scaling | G0/G1/G2 PASS (finite) | `G3-T NOT EVALUATED`; no claim of asymptotic P=NP bound. |
| **Next Rd** | `GON-001A` | Rewiring relational graph geometry | G0/G1/G2 PASS | **G3-G NEGATIVE:** No stable emergent dimension without imposing one. |
| **Gitwood** | `TSX-001A`–`002` | Persistent search, delayed feedback, vocabulary drift, utility vs. attention | G0/G1 PASS | **G2 NEGATIVE** scalar on `001B`, `001C`, `002` (Pareto trade-offs only); losses on rapid obsolescence. |
| **Gitwood** | `TSX-003` | Integrated Activity (A) vs. MVP Gitwood (B) vs. Adaptive Gitwood (C) | G0 PASS | Adaptive Fold pinning spiked Gini (`0.315 -> 0.520`) & pings (`17.4% -> 22.9%`). |
| **Gitwood** | `TSX-004` | Execution/Allocation decoupling (`C0`–`C5`) + 2×2 Factorial | G0/G2 PASS (`C4`) | `C3` net-value CI crosses zero; MVP `B` remains on 3D Pareto frontier. |
| **Gitwood** | `TSX-005` | Three-pillar allocation (Discovery/Execution/Preservation) + adversarial controls | G0/G1/G2a/G2b PASS | **`A1` flat-dividend surprise** in clean worlds (collapses `27%` under Sybils); **`E_uncertain_attribution` NEGATIVE** (`-8.04%` net val for `A4` at `3×` audit cost). |
| **Gitwood** | `TSX-005B` | Builder–Evaluator coupling $\rho$ & economic mode collapse | G0/G1/G2 PASS (`M2`) | **Inverted-U:** Complete decoupling (`M4`, $\rho=0$) loses `-1.52%` to `-56.8%` via fragmentation; `M0` wins `R_stable` by `+2.70%`. |
| **Gitwood** | `TSX-006` | Adaptive Assurance (dynamic $\rho_t, a_t$, charged metareasoning) | G0/G1/G2a PASS (`T1`–`T4`) | **NEGATIVE** vs. `S0` in `T0_stable` (`-1.66%`) and `T5_costly_meta` (`-4.72%`). |
| **Bottega** | `TSX-007` | Single-function local physical storefront trust economics | G0/G1 PASS (`B0` `L3`) | **NEGATIVE** across `B1`–`B5`; naive local trust (`L2`) worst everywhere; `L3` `B0` win came with `6.67%` FA. |
| **Bottega** | `TSX-008` | Multiplexed 7-function physical infrastructure at matched assurance (`0.20%` FA) | G0/G1/G2a PASS | Single-function `P1` loses `-7.5K` to `-21.3K`; scheduled pop-ups (`P3`) beat permanent storefronts in 4/6 regimes. |
| **Bottega** | `TSX-009` | Local information bounties & distributed Fold reuse (7D assurance) | G0/G1/G2a PASS (5/6) | **NEGATIVE (Cost)** on one-off queries (`K1`, `-7.92%` vs. Remote); static Fold (`I2`) amplifies FA/FR to `14%–16%`. |
| **Market** | `TSX-010` | External buyer WTP, cash revenue vs. hypothetical value, solvency | G0/G1/G2 PASS (`M2`) | **`M4` proactive reval** goes insolvent in 4/6 regimes; **all 5 mechanisms insolvent** in `D4_sparse_long_tail`. |
| **Intent** | `TSX-011A`–`11D` | Strategic pledging, intent folding, ring-fenced discovery, forward commitments | G0 PASS (`11A/C/D` PASS) | **`11B` NEGATIVE on treasury cash** (`-106.0`) when isolated escrows already clear; noisy folding (`B2`) insolvent. |
| **Firm** | `TSX-012` | Integrated Self-Funding Factory (strict escrow vs. unrestricted cash) | G0 PASS (`F0`–`F2` PASS) | **`O3` INSOLVENT (`0%` survival)** in `F3_strategic_adv` and `F4_sparse_starve` while `O2` survives `100%`. |
| **Firm** | `TSX-013` | Reversible 5-stage Emergent Firm, Dormancy (`F5`), Federation (`F6`) | G0/G1/G2 PASS | Reproduces `E3` failure on fresh seeds; `E4`/`E5` restore `100%` survival (still starts with `400.0` seed capital). |
| **Energy** | `TSX-014` | Capability Abundance under Energy Scarcity (50%/90%/99% Energy Winters) | G0/G1/G2 PASS | `W5` raises chronic-scarcity allocation Gini (`0.659` vs. `W4`'s `0.160`). |
| **Energy** | `TSX-015` | Cost of Remaining Capable (matched flat archive `A1`, decay, departure, corruption, novelty) | G0/G1 PASS | Generic flat archive (`A1`) captures most benign-winter gain; **`A2` loses `-3.08%` `V/E` to `A1` at `5×` archival cost (`S2`)**; `A4` cuts Gini `-59.7%` at `-15.0%` `V/E`. |
| **Complexity** | `TSX-016` | Accumulated Intelligence $C(n,t)$ (Model vs. Frozen-Node Network vs. Hybrid) | G0/G1/G2 PASS | **`X2` OOD Falsification:** Model `G2` beats frozen-node `G3` by `3.30×` at `85%` OOD novelty; **`X1` density cliff** inflates unclipped `G3` cost `3.66×`. |
| **Agency** | `TSX-017` | Emergent Feedback Winter (40 identical RL agents, zero cohorts) | G0/G1/G2 PASS | **Emergent trust scarring (`0.051`)** persists after Feedback Winter even as `E3` productivity rebounds to `73.1%`. |
| **Agency** | `TSX-018` | Reinvestment of Liberated Intelligence (abundant vs. limited frontier) | G0/G1/G2 PASS | Pure exploration (`R3`) burns `80K` on empty frontier; `R6` requires Sybil-resistant distribution in open networks. |
| **Society** | `TSX-019` | Economics of Trust Repair (strict voluntary consent, `0` forced coops) | G0/G1/G2 PASS | Pairwise repair (`T2`/`T3`) hits slow $O(N^2)$ bottleneck; `T0` reset bleeds `5,418` under chronic defectors (`B1`). |
| **Society** | `TSX-020` | The Agency Dividend (exact 5-bucket destination of realized surplus) | G0/G1/G2 PASS | Pure dividend (`D3`) stagnates (`×1.00`); pure reinvestment (`D2`) returns `0` human time. |
| **Society** | `TSX-021` | Sustainable Civilization ($T=1,000$, 10 turnovers, Energy & Feedback Winters) | G0/G1/G2 PASS | Stylized macro-model; requires adversarial replication of behavioral parameters. |

---

## 2. Adversarial Replication Checklist (Highest-Priority Assumptions to Challenge)

Before citing Cycle I results as real-world economic predictions, independent reviewers should explicitly attack:
1. **Behavioral Parameter Sensitivity (`TSX-017`–`TSX-021`):** Later integrated simulations (`TSX-020`, `TSX-021`) encode stylized macro-parameters (e.g., reinvestment concavity, turnover retention, Jevons drift). Adversarial replications should sweep these parameters across wide worst-case grids to locate failure regions.
2. **Formal $O(N)$ vs. $O(N^2)$ Scaling Study for Trust Repair (`TSX-019`):** `TSX-019` fixed $N = 30$. A dedicated scaling study across $N \in \{10, 30, 100, 300\}$ is required to formally verify whether verified history (`T1`) and voluntary forking (`T4`) preserve their scaling advantage as network size grows and sybil/collusive entry scales.
3. **Strategic Game-Theoretic Equilibrium (`TSX-010`, `TSX-011A`):** `TSX-011A` tested parameterized waiting/shading; adversarial multi-round equilibrium agents (e.g., learning snipers who wait for escrow thresholds) should be tested against `A2_early_pledger_rebate`.
4. **Physical & Legal Friction (`TSX-008`, `TSX-012`, `TSX-013`):** Commercial lease break clauses, regulatory escrow custody rules, and human re-onboarding friction after multi-month dormancy are not captured by simple scalar transition fees.

---

## 3. Minimum Viable Gitwood & MetaSPN Season Zero Pilot Protocol

To transition from synthetic evidence to empirical measurement with consenting human participants:
- **Unit of Record (Gitwood Fold):** Immutable artifact/observation ID, contributor provenance graph, acquisition timestamp, explicit scope & validity conditions, and revalidation triggers.
- **Core Pilot Loop (MetaSPN Season Zero):**
  1. Participants express concrete local or computational needs as **unresolved intents** (pooled escrow or bounties, never speculative upfront burn).
  2. Verified contributors fulfill intents; Gitwood preserves the resulting artifacts and provenance independently of contributor activity/labels.
  3. Downstream reuse triggers transparent, budget-balanced **early-pledger rebates** and **three-pillar (Discovery / Execution / Preservation) contributor credits**.
- **Five Mandatory Empirical Measurements:**
  1. *Realized reuse multiplier* per preserved observation/artifact.
  2. *Actual cash/credit capture vs. hypothetical avoided effort.*
  3. *Measured verification & revalidation overhead* (and false-accept / staleness rate).
  4. *Voluntary participant non-activity continuity* (do contributions remain useful and credited during voluntary absence?).
  5. *Voluntarily reclaimed human time* reported by participants without loss of economic standing.
