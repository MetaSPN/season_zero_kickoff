# Contributing to MetaSPN Season 0 (`CONTRIBUTING.md`)

MetaSPN is an open, evidence-first research and broadcast network. We welcome replications, counterexamples, stronger baselines, cross-program links, teaching translations, and local station forks.

---

## 1. Code of Conduct

- **Judge claims and artifacts, never intrinsic human worth.** Critique methods, baselines, math, and assumptions rigorously while treating people with respect.
- **Honesty over hype.** Null results, boundary failures, and retractions are celebrated deliverables.
- **Consent and privacy first.** Never submit private correspondence, unconsented personal data, credentials, or copyrighted third-party materials without clear rights.
- **No fabricated evidence or backdated timestamps.** Record unknowns explicitly as `null`.

---

## 2. Rights & Provenance Checklist (Mandatory for Every Submission)

- [ ] I own the rights to all original text, code, and media I am submitting, OR I have included explicit upstream license/permission records.
- [ ] No private local home-directory paths, API keys, tokens, or unconsented personal/participant data appear in the submission.
- [ ] Every external claim links to its exact original primary source URL and release date (or is marked as an unverified watch entry).
- [ ] Resource costs are logged honestly (`null` for unmeasured units; physical Joules reported only if directly hardware-measured).

---

## 3. Contributor Submission Template

```markdown
### Submission Title
- **Category:** [Replication | Counterexample/Baseline | Cross-Program Link | Structural Transfer | Teaching | Application/Station Fork]
- **Target Question ID(s):** (e.g., Q-003)
- **Target Claim / Event ID(s):** (e.g., clm-cycle1-001)
- **Claim Type:** [formally_proved | empirically_observed | replicated | synthetic_simulation | exploratory | failed_or_null | proposal]
- **Scope & Assumptions:**
- **Strongest Matched Baseline:**
- **Exact Reproduction Command(s) & Environment:**
- **Primary Evidence & SHA-256 Hashes:**
- **Resource Receipt (USD, tokens, CPU, wall clock, human time, measured Joules or null):**
- **What Would Falsify This Submission:**
```

---

## 4. Independent Verification, Disputes & Corrections

- **Verification:** A submission moves from `unreviewed` to `independently_replicated` only after a clean-room third party reproduces the exact artifact/test and appends a `verification` event to `chronology/events.jsonl`.
- **Disputes:** Open a dispute issue citing the exact `claim_id` or `event_id`, the specific assumption or baseline challenged, and reproducible counter-evidence. Disputed claims are marked `verification_status: "disputed"` immediately; open questions may be downgraded at any time.
- **Corrections:** Never edit frozen history. Append a `correction` event with `supersedes: ["<old-event-id>"]` and add a row to [CORRECTIONS.md](CORRECTIONS.md).

---

## 5. Transparent Game Metrics

All Season 0 submissions are evaluated using the 7-dimensional vector rubric in [open-questions/challenges.md](open-questions/challenges.md): verified task progress, retained evidence integrity, independent replication, generalization, full lifecycle resource cost, negative results/counterexamples, and translation/teaching quality.
