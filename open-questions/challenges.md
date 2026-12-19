# Humanity's Open Questions — Season 0 Challenge Board

**Rule of the Arena:** We judge **claims, reproductions, counterexamples, and artifacts**—never intrinsic human worth. No points are awarded for raw theorem count, posting volume, or attention alone.

---

## 1. Six Challenge Categories

### Category 1 — Reproduce an Existing Result
- **CH-001 (Cycle I Manifest & Clean-Room Check):** Independently verify `RELEASE_CANDIDATE/SHA256SUMS` and `research/cycle-i/CYCLE_I_MANIFEST.sha256` on a clean machine and submit a signed verification receipt.
- **CH-002 (TSX-019 Scaling Replication):** Independently replicate `TSX-019` across $N \in \{10, 30, 100, 300\}$ to test whether verified history (`T1`) and voluntary forking (`T4`) preserve $O(N)$ vs. $O(N^2)$ scaling under Sybil/collusive entry.

### Category 2 — Find a Stronger Baseline or Counterexample
- **CH-003 (Adversarial Parameter Sweep on `TSX-017`–`TSX-021`):** Attack the stylized macro-parameters (reinvestment concavity, turnover retention, Jevons drift) across worst-case grids and publish every newly discovered failure region.
- **CH-004 (Learning Sniper vs. Assurance Rebates):** Build a multi-round learning sniper agent against `TSX-011A` (`A2_early_pledger_rebate`) to test whether strategic waiting breaks escrow clearing.

### Category 3 — Connect Two Previously Independent Results
- **CH-005 (Cross-Program Equivalence or Separation):** Submit a formally scoped `relationship` record connecting an external open-source result to a Cycle I or Temporal Dynamics claim—with explicit matching assumptions, counterexamples, and full discovery cost.

### Category 4 — Demonstrate Useful Transfer on Held-Out Tasks
- **CH-006 (Strict STO-003B Physical Dataset Qualification):** Qualify (or rigorously abstain on) an independently occurring physical dataset against decoy and direct-caching baselines (`Q-004`).

### Category 5 — Teach a Relationship Through a Different Representation
- **CH-007 (Multi-Modal Pedagogical Translation):** Translate any verified Cycle I mechanism *and its strongest failure mode* (e.g., `TSX-016` OOD falsification or `TSX-007` storefront failure) into an interactive explainer, audio segment, or visual lesson without distorting scope.

### Category 6 — Engineer a Working Application Preserving Attribution & Increasing Agency
- **CH-008 (Minimal Gitwood / Newsroom Fork):** Fork `broadcast/newsroom/` to create a local station or domain digest that preserves event IDs, correction links, and verification labels while adding local editorial autonomy.

---

## 2. Vector Scoring Rubric

Every submission is evaluated as a **7-dimensional vector** (never collapsed into a single vanity number):
1. **Verified task progress** — Does it meet explicit resolution criteria?
2. **Retained evidence integrity** — Are hashes, inputs, seeds, and environments complete?
3. **Independent replication** — Did a clean-room third party reproduce it?
4. **Generalization** — Does it hold on held-out or out-of-distribution cases?
5. **Full lifecycle resource cost** — Are USD, tokens, CPU, wall clock, storage, human time, and (where measured) Joules honestly logged?
6. **Negative results & counterexamples** — Did it surface a genuine failure mode or stronger baseline?
7. **Translation & teaching quality** — Does it make reproduction and understanding cheaper for the next person?
