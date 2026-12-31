# Negative Results, Falsifications, and Boundary Findings Registry

**Principle:** A null result, boundary failure, or falsification is a first-class scientific deliverable. No claim in the MetaSPN Season 0 corpus may be cited without its matched baseline and strongest recorded failure mode.

---

## 1. Cycle I Negative & Boundary Findings (`SSX-001A` → `TSX-021`)

| ID | Study | Tested Mechanism | Recorded Negative / Boundary Result | Implication for Design |
| :--- | :--- | :--- | :--- | :--- |
| `NEG-001` | `SSX-001A`–`003A` | Architecture-specific SAT reuse | Negative architecture-specific SAT economics under full lifecycle accounting | Reuse must amortize discovery and indexing cost across multiple episodes. |
| `NEG-002` | `SSX-003B1` | Online per-step metareasoning | **G2 NEGATIVE:** Online per-step lookahead cost exceeds residual solver savings | Do not run expensive online metareasoning per step; amortize structural compilation instead. |
| `NEG-003` | `SSX-003B2` | Blind structural compilation | Local churn `+69.0%`; requires multi-episode lifetime $L^* \in \{2, 3, 5\}$ to break even | One-shot tasks lose money under structural compilation. |
| `NEG-004` | `SSX-003C1` | Blind empirical sensor relevance | Net losses under sparse/expensive sensor pools; `C1c` confidence interval crosses zero (`UNRESOLVED`) | Sensor preservation requires pool density and cost ceilings. |
| `NEG-005` | `SSX-003C2` | Compositional XOR synergy | **`D8` failure:** YES-conditioned gate retained uneconomical sensor groups | Admission gates must reject net-negative groups, not merely high-hit groups. |
| `NEG-006` | `SSX-003C3` | Cross-family structural transfer | Asymmetric transfer matrix; **negative transfer on `E8`**; blind mapping costs matter | Never assume symmetric or free transfer across problem families. |
| `NEG-007` | `SSX-003C4` | Nonstationary drift & selective forgetting | **NEGATIVE on `F0`–`F3`, `F5`–`F7`**; selective invalidation only pays under cost/availability drift (`F4`) | Forgetting policies can harm performance outside specific drift regimes. |
| `NEG-008` | `FNI-001A/B` | Frozen-node edge-only Boolean synthesis | **G2-N NEGATIVE** (`001A`) / **UNRESOLVED** (`001B`) vs. warm modular synthesis | Edge-only frozen-node rewiring is not universally superior to modular synthesis. |
| `NEG-009` | `GON-001A` | Rewiring relational graph geometry | **G3-G NEGATIVE:** No stable emergent dimension without imposing one | Emergent dimensionality cannot be assumed from unconstrained rewiring. |
| `NEG-010` | `TSX-001B/C`, `TSX-002` | Persistent search under vocabulary drift | **G2 NEGATIVE** on scalar net gain (Pareto trade-offs only); losses under rapid obsolescence | Rapidly obsolescing domains destroy persistence ROI. |
| `NEG-011` | `TSX-003` | Adaptive Fold pinning | Adaptive pinning spiked Gini (`0.315 -> 0.520`) and pings (`17.4% -> 22.9%`) | Coupled execution and reward concentrates power and noise. |
| `NEG-012` | `TSX-005` | Three-pillar allocation under uncertain attribution | **`E_uncertain_attribution` NEGATIVE** (`-8.04%` net value for `A4` at `3×` audit cost); `A1` flat dividend collapses `27%` under Sybils | Attribution audits have a cost ceiling; flat dividends fail under Sybil attacks. |
| `NEG-013` | `TSX-005B` | Complete builder–evaluator decoupling ($\rho=0$) | **Inverted-U:** Complete decoupling (`M4`) loses `-1.52%` to `-56.8%` via fragmentation; `M0` wins `R_stable` by `+2.70%` | Both total coupling and zero feedback fail; balanced coupling is required. |
| `NEG-014` | `TSX-006` | Adaptive Assurance metareasoning | **NEGATIVE** vs. static `S0` in `T0_stable` (`-1.66%`) and `T5_costly_meta` (`-4.72%`); internal-confidence `S4` fails `-22.3%` under collusion | Adaptive skepticism loses money in calm worlds or when metareasoning is expensive. |
| `NEG-015` | `TSX-007` | Single-function local physical storefront (Bottega) | **NEGATIVE across `B1`–`B5`** (5 of 6 regimes); naive local trust (`L2`) worst everywhere; `L3` `B0` win still carried `6.67%` false accepts | Single-function storefronts are economically unviable in most regimes; local attestations must never replace claim-level verification. |
| `NEG-016` | `TSX-008` | Multiplexed physical storefront vs. pop-ups | Single-function `P1` loses `-7.5K` to `-21.3K`; scheduled pop-ups (`P3`) beat permanent storefronts in `4/6` regimes | Do not commit to permanent physical leases where pop-ups dominate. |
| `NEG-017` | `TSX-009` | Local information bounties & static Fold | **NEGATIVE (Cost)** on one-off queries (`K1`, `-7.92%` vs. Remote); static Fold (`I2`) amplifies FA/FR to `14%–16%` | Local bounties require repeated reuse and active revalidation. |
| `NEG-018` | `TSX-010` | External buyer WTP & proactive revalidation | **`M4` proactive reval insolvent in `4/6` regimes**; **all 5 mechanisms insolvent in `D4_sparse_long_tail`** | Sparse long-tail markets bankrupt proactive maintenance. |
| `NEG-019` | `TSX-011B` | Intent folding when isolated escrows already clear | **NEGATIVE on treasury cash** (`-106.0`); noisy folding (`B2`) goes insolvent | Only fold stranded unresolved intents; never fold clearing escrows. |
| `NEG-020` | `TSX-012` | Integrated Self-Funding Factory (`O3`) | **`O3` INSOLVENT (`0%` survival)** in `F3_strategic_adv` and `F4_sparse_starve` while basic demand-funded `O2` survives `100%` | Unthrottled integrated factories fail under adversarial or starvation stress unless reversible dormancy (`TSX-013`) is added. |
| `NEG-021` | `TSX-015` | Relational Fold vs. flat archive (`A1`) | Generic flat archive captures most benign-winter gain; **`A2` loses `-3.08%` `V/E` to `A1` at `5×` archival cost (`S2`)** | Relational metadata overhead (`20%`) only pays off under departure, corruption, or novel demand. |
| `NEG-022` | `TSX-016` | Frozen-node network (`G3`) under OOD novelty & high density | **`X2` OOD Falsification:** Model `G2` beats frozen-node `G3` by `3.30×` at `85%` OOD novelty; **`X1` density cliff** inflates unclipped `G3` cost `3.66×` | Frozen-node networks fail under high OOD novelty and without aggressive clipping. |
| `NEG-023` | `TSX-017` | Emergent Feedback Winter recovery | **Emergent trust scarring (`0.051`)** persists after Feedback Winter even as `E3` productivity rebounds to `73.1%` | Productivity recovery alone does not repair damaged social trust. |
| `NEG-024` | `TSX-018` | Pure exploration reinvestment (`R3`) | Pure exploration burns `80K` on an empty frontier (`C1`); attention competition (`R0`) burns `100%` of liberated energy | Liberated compute requires adaptive stopping and reinvestment rules. |
| `NEG-025` | `TSX-019` | Pairwise trust repair & reputation wipes | Pairwise repair (`T2`/`T3`) hits slow $O(N^2)$ bottleneck; naive reset (`T0`) bleeds `5,418` under chronic defectors (`B1`) | Trust repair requires $O(N)$ verified history or voluntary verified forking. |
| `NEG-026` | `TSX-020` | Pure dividend (`D3`) vs. pure reinvestment (`D2`) | Pure dividend stagnates (`×1.00`); pure reinvestment returns `0` human time | Balanced allocation is required to avoid stagnation or endless compulsory work. |

---

## 2. Cross-Program Negative & Boundary Findings

| ID | Program | Artifact | Recorded Negative / Boundary Finding |
| :--- | :--- | :--- | :--- |
| `NEG-027` | **Cross-Program Literature Audit** | `cross-program-literature-audit/LITERATURE_AUDIT_REPORT.md` | **Zero novel mathematical theorems** in OTC propositions relative to classical complexity and information theory. Value lies in operational accounting and experimental apparatus, not new asymptotic theorems. |
| `NEG-028` | **Structural Transfer Observatory (`STO`)** | `structural-transfer-observatory/PHASE-II-OBSERVATION-FIRST-REPORT.md` | **Documented qualification failure (`STO-003B`):** Atlas has 7 families and `0` physically measured; only 1 third-party-checkable candidate found (apparatus, not an independently occurring process). Prepared-lease mechanism failed analytical comparison vs. caching (`STO-002A` unexecuted). |
| `NEG-029` | **Observer Network Metrology (`MET-001C`)** | `observer-network-metrology/CONSOLIDATION-MET-001.md` | **`MET-001C` accepted negative result** on bounded prediction; program frozen/dormant, no further predictive-model optimization authorized. |
| `NEG-030` | **Temporal Observer Networks (`OND-004A`)** | `temporal-observer-networks/CONSOLIDATION-OND-004.md` | Stopped under preregistered rule after `OND-004A`; `OND-004B–E` not authorized; prices are abstract integers, not calibrated physical expenditure. |
| `NEG-031` | **Feasible Future Dynamics (`FFD-001`)** | `feasible-future-dynamics/CONSOLIDATION-FFD-001.md` | `FFD-001A` gate condition 5 rests on unproven hardness; `FFD-001B` verified `CF` is NP-complete for explicit instances; no synthetic search tournament authorized. |
| `NEG-032` | **Knowledge Persistence Dynamics (`KPD-001A`)** | `knowledge-persistence-dynamics/README.md` | In `autonomous-capability-growth`, attempts 1 and 2–4 share identical launcher hash, policy, and limits yet produce opposite verdicts (all 10 controls pass vs. all 10 fail), falsifying simple coordinate-only reuse prediction. |
| `NEG-033` | **Open Score (`OS-003B`)** | `open-score/SOURCE_PROVENANCE.md` | **No evidence found** that White Mirror encodes computational instructions; 17% glyph-grid reconstruction uncertainty remains unresolved; connection is an unverified proposal only. |
| `NEG-034` | **Temporal Dynamics Observatory (P vs NP Watch)** | `state/dormancy_state.json` | 13 consecutive dormant calendar days (`2026-12-04`–`2026-12-18`) due to environment DNS restriction; `observation_outcome: "observation_unavailable"`; upstream commit delta unknown until reconnection. |
| `NEG-035` | **PREREG-001 (continuous broadcast, MetaSPN goal 1)** | `research/cycle-ii/preregistrations/PREREG-001-OUTCOME.md` | **Goal not met:** no 24-hour acceptance run started by the latest start (2026-12-30 23:59 EST), so A1 and A6 fail; A2, A4, A5 shown off air only; A3 met on 2 of 3 timed preps. `frc-006` resolved negative. The remaining 4 h of work all needed the stream host, which no session reached. |
