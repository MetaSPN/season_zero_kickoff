# MetaSPN Season 0 — Interoperable Data Schemas (`v0.1`)

All machine-readable records in `chronology/`, `open-questions/`, and `broadcast/` conform to the Draft 2020-12 JSON Schemas in this directory:

| Schema File | Governs | Key Invariants |
| :--- | :--- | :--- |
| `event.schema.json` | `chronology/events.jsonl` | Separates `occurred_at`, `first_documented_at`, `public_disclosed_at`, and `recorded_at`; separates `claim_type` from `verification_status`; enforces explicit `null` for unknowns; supports `supersedes` for append-only corrections. |
| `claim.schema.json` | `chronology/claims.jsonl` | Binds stable `claim_id` to `study_id`, `scope`, `assumptions`, `baseline_comparator`, and `question_ids`. |
| `artifact.schema.json` | Embedded evidence entries | Enforces permitted relative path or URL (`locator`), optional 64-hex `sha256`, and explicit `license`. Public records must never contain private local paths. |
| `relationship.schema.json` | `chronology/relationships.jsonl` | Strict enum for `relationship_type` (`same_under_assumptions`, `partial_overlap`, `generalization`, `specialization`, `independent_rediscovery`, `transfer`, `contradiction`, `unknown`), explicit counterexamples and confidence. |
| `forecast_outcome.schema.json` | `chronology/forecasts_and_outcomes.jsonl` | Keeps unresolved predictions `unresolved`; never invents `stated_probability` (`null` if unstated). |
| `question.schema.json` | `open-questions/questions/*.json` | Separates `category` (`formal_conjecture`, `empirical_target`, `engineering_challenge`, `normative_question`) from `status` (`open`, `partial_progress`, `candidate_resolution`, `verified_within_scope`, `disputed`, `resolved_by_accepted_criteria`). |
| `cost_receipt.schema.json` | Resource receipts across all records | Multi-unit vector (`usd`, `tokens`, `cpu_seconds`, `wall_clock_seconds`, `storage_bytes`, `measured_energy_joules`, `human_minutes`); `null` = unmeasured, never zero; never converts proxies to physical Joules. |
| `episode_package.schema.json` | Show/episode bundles & mutations | Tracks `show_id`, `episode_id`, `version`, `parent_episode_id`, `input_digest_sha256`, rights, attribution, change notes, and review gate (`draft_inputs_only` until explicitly authorized). |
| `news_digest.schema.json` | `broadcast/news_digest.json` | Deterministic daily output with explicit `no_material_update` flag, source hash manifest, gated stories, corrections, negative results, and completeness gaps. |
