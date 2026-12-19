# Episode Mutation & Station Forking Guide (`EPISODE_MUTATION_GUIDE.md`)

**Core Principle:** Future Radio is the inaugural broadcast of our Internet 2.0 initiative, **not** the sole allowable implementation. Any community, researcher, or local studio can fork the newsroom pipeline and mutate an episode into a child show with its own editorial voice, segment order, language, or focus—without central editorial lock-in.

---

## Non-Negotiable Provenance Invariants

When you mutate an episode into a child show:
1. **Never overwrite the parent:** Always assign a new `episode_id` and link `parent_episode_id` to the source episode.
2. **Preserve factual bindings:** Every factual claim retains its `event_id`, `input_digest_sha256`, `source_evidence`, `verification_status`, and `supersedes` correction links.
3. **Never auto-clone copyrighted media or voices:** Do not copy another creator's voice models, music recordings, or copyrighted scripts without explicit rights. Child stations supply their own cleared voices and media.
4. **Maintain the attribution chain:** Append your station's credit and change notes alongside the parent attribution.

---

## One-Command Local Digest & Mutation Workflow

Run from inside `RELEASE_CANDIDATE/` (requires Python 3.10+ stdlib only):

```bash
# 1. Generate the canonical parent kickoff digest + episode package
python3 -m broadcast.newsroom.cli digest \
  --root . \
  --input broadcast/inputs/drop-2026-12-18-freeze.json \
  --input broadcast/inputs/delta-2026-12-19-launch.json \
  --out-json broadcast/news_digest.json \
  --out-md broadcast/news_digest.md \
  --out-episode broadcast/fixtures/parent_episode_package.json

# 2. Mutate into a child show with custom segment order and locale
python3 -m broadcast.newsroom.cli mutate \
  --parent broadcast/fixtures/parent_episode_package.json \
  --show-id lancaster-local-radio \
  --episode-id llr-s0-ep01-bottega-focus \
  --segments seg-01-internet-2-0-signal,seg-06-bottega-q1-roadmap,seg-03-own-research-drop,seg-08-closing-cta \
  --change-note "Prioritized Lancaster Bottega Q1 roadmap and Cycle I failure modes for local community listeners." \
  --attribution "Lancaster Local Radio Community Desk (CC-BY-SA-4.0)" \
  --locale en-US \
  --out broadcast/fixtures/child_episode_mutation.json
```
