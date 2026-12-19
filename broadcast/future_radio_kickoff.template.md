# Future Radio — MetaSPN Season 0 Kickoff Episode Template (`v0.1`)

> **Production Status:** `draft_inputs_only` — **TEMPLATE AND INPUT SPECIFICATION ONLY (NOT A COMPLETE SCREENPLAY OR RENDERED AUDIO).**  
> **World & Sound Architecture (Preserved for Next-Turn Scriptwriting):**
> - **Hosts & Ensemble:** **Leonardo** (*winds* — inquiry, opening signal, practical craft), **Borges** (*strings* — archive, memory, counterexamples, paradox), **Agnolo & the Unspoken Orchestra** (*percussion* — verification beats, structural rhythm, transitions).
> - **Editorial Guardrail 1:** Hosts do **not** discuss time travel directly (unless Leo explicitly requests a change).
> - **Editorial Guardrail 2:** Narrative metaphors and musical motifs are strictly separated from factual claims. Every factual assertion must bind to an `event_id`, `verification_status`, and `evidence` pointer from `broadcast/news_digest.json`.
> - **Fallback Guarantee:** This template renders cleanly even when **zero** external research drops are verified (`Segment 4` automatically falls back to an explicit no-external-update watch capsule).

---

## Segment 1 — `seg-01-internet-2-0-signal` *(Swappable Intro)*
- **Musical Cue:** *Winds (Leonardo) + sparse percussion pulse (Agnolo).*
- **Purpose:** Open the inaugural broadcast of **our Internet 2.0 initiative** (explicitly without claiming exclusive priority over unrelated Internet 2.0 projects). Invite listeners not merely to consume the show, but to **replicate and mutate** the research and the broadcast format itself.
- **Required Input Bindings:** `digest.digest_id`, `digest.manifest.digest_sha256`, `vision/INTERNET_2_0_DECLARATION.md`.

## Segment 2 — `seg-02-math-solved-provocation` *(Swappable Hook)*
- **Musical Cue:** *Strings (Borges) entering with dry, measured counterpoint.*
- **Purpose:** Frame the opening provocation carefully: *"Suppose someone claims math has been solved at a fundamental unit. So what?"*
- **Calibration Rule (Mandatory):** Check `evt-watch-walter-001.editorial_gate`. If `gated_watch_only`, explicitly state that Walter's original URL, exact wording, and formal mathematical scope are **not yet verified**, do **not** quote him verbatim as verified, and do **not** announce that math, P vs NP, or any open problem is solved. Pivot to the action plan: verifiable progress, affordable replication, and human agency.
- **Required Input Bindings:** `evt-watch-walter-001`, `open-questions/questions/Q-001.json`.

## Segment 3 — `seg-03-own-research-drop` *(Core Evidence Block)*
- **Musical Cue:** *Full chamber balance — winds, strings, and crisp percussion markers on every failure mode.*
- **Purpose:** Present our own frozen Dec 18 research drop (`SSX-001A` → `TSX-021`, `394` verified files, `THE_ECONOMICS_OF_ACCUMULATED_INTELLIGENCE.md`) **paired equally with our strongest negative results and corrections**:
  - Highlight `CROSS-RAD-001` (`zero novel mathematical theorems`), `STO-003B` (`documented qualification failure`), `TSX-007` (`single-function storefronts negative in 5/6 regimes`), `TSX-012` (`O3` insolvent in `F3`/`F4`), `TSX-015` (`A2` loses `-3.08%` at `5×` cost), and `TSX-016` (`G2` beats `G3` `3.30×` at `85%` OOD novelty).
  - Explicitly note limitations: synthetic behavioral parameters, unmeasured physical energy (`null`), and 13-day P vs NP observatory DNS dormancy (`evt-20261218-tdo-dormant`).
- **Required Input Bindings:** `evt-20261218-cycle1-001`, `evt-20261218-cycle1-neg-001`, `evt-20261208-crossrad-001`, `evt-20261214-sto-001`, `evt-cor-001`..`evt-cor-005`.

## Segment 4 — `seg-04-external-drops-capsule` *(Optional / Swappable Capsule)*
- **Musical Cue:** *Muted percussion beat (Agnolo) signaling an open watch window.*
- **If Cleared External Drops Exist:** Render one bounded capsule per verified/cleared external source with original URL, author attribution, license, claims as stated, and verification status.
- **Explicit No-Update Fallback (Active in Season 0 Genesis):** *"No independent external December drops have been verified and cleared for redistribution at this cutoff (`evt-watch-dec-drops-001`). Rather than speculating or filling airtime, the watch ledger stays open."*

## Segment 5 — `seg-05-open-questions-arena` *(Game & Arena Block)*
- **Musical Cue:** *Rhythmic percussion + rising winds.*
- **Purpose:** Introduce **MetaSPN — The Future Is a Team Sport**, the 6 seeded Open Questions (`Q-001`–`Q-006`), the 6-category Challenge Board (`CH-001`–`CH-008`), and the 7-dimensional vector scoring rubric (judging claims and artifacts, never human worth). Outline the proposed Season 0 calendar (`Dec 19` → `Jan 2027`).
- **Required Input Bindings:** `open-questions/index.json`, `open-questions/challenges.md`, `vision/METASPN_SEASON_0.md`.

## Segment 6 — `seg-06-bottega-q1-roadmap` *(Civic Infrastructure Block)*
- **Musical Cue:** *Warm strings (Borges) + grounded acoustic percussion.*
- **Purpose:** Present the **provisional** Q1 2027 goal of opening the first public-facing **Bottega Bodega** in a Lancaster, Ohio, area mall by March 31, 2027, alongside the transparent fundraising investigation goals and non-negotiable Bottega operating principles (listen, ground with evidence, preserve with consent, zero medical/mental-health treatment claims).
- **Calibration Rule (Mandatory):** State clearly that this is a provisional goal—no lease, sponsor, dollar target, or guaranteed opening is claimed.
- **Required Input Bindings:** `vision/BOTTEGA_Q1_ROADMAP.md`, `vision/FUNDRAISING_READINESS.md`.

## Segment 7 — `seg-07-factory-agency-loop` *(Economic & Replication Blueprint)*
- **Musical Cue:** *Interlocking winds and strings demonstrating counterpoint without central dominance.*
- **Purpose:** Explain the factory loop (`cleared capabilities -> valuable products/services -> actual realized surplus -> transparent attribution & reinvestment`) and how any community can fork both the research and the broadcast pipeline (`broadcast/EPISODE_MUTATION_GUIDE.md`). Explicitly state no projected returns or dividends are claimed as realized.
- **Required Input Bindings:** `vision/FUNDRAISING_READINESS.md`, `broadcast/EPISODE_MUTATION_GUIDE.md`.

## Segment 8 — `seg-08-closing-cta` *(Swappable Outro)*
- **Musical Cue:** *Unspoken Orchestra resolution; winds fade last.*
- **Purpose:** Clear closing invitation with four concrete actions:
  1. Contribute a bounded claim, counterexample, or stronger baseline (`CONTRIBUTING.md`).
  2. Replicate a Cycle I result or run an adversarial parameter sweep (`REPLICATION.md`).
  3. Fork `broadcast/newsroom/` to launch your own local station (`EPISODE_MUTATION_GUIDE.md`).
  4. Help investigate or propose a local Bottega Bodega blueprint (`BOTTEGA_Q1_ROADMAP.md`).
