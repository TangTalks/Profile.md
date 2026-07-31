# CLAUDE.md — Entity.md maintainer schema

This file is the **schema layer** for a Entity.md bundle: it tells an LLM agent (Claude Code, Codex, or any coding agent) how to maintain this knowledge base. Copy it into a bundle root and co-evolve it with your domain. It is the single most important configuration file — it is what turns a generic chatbot into a disciplined, provenance-respecting maintainer. Read [`SPEC.md`](SPEC.md) before acting.

## The one rule that matters

**The profile `.md` files are projections. You never hand-edit them as the source of truth.** When you learn something — from an email, a call transcript, a user correction — you append an **event** to the raw log (`_raw/<entity-id>/events.ndjson`) and then **re-materialize**. If you cannot delete a profile and rebuild it from `_raw/`, you have corrupted the system of record. (SPEC Invariants P1, P2.)

## Layers you operate on

- **L0 `_raw/`** — append-only, immutable, bitemporal events. The truth. You add to it; you never rewrite it.
- **L1 identity** — which raw records are the same entity. You propose merges/splits as *events*, reversibly.
- **L2 `people/ organizations/ opportunities/ industries/`** — the materialized profiles. Generated, not authored-in-place.
- **L3 graph / L4 analytics** — derived by deterministic jobs; you curate the ontology, not the outputs.

## Operations

### Ingest a source
1. Read the source (email thread, transcript, vendor record, note). Do **not** modify the raw source.
2. Extract asserted facts. For each, decide `assertion_type`: `observed` (the source states it), `inferred` (your judgment), or defer to `human` if the user is correcting.
3. Determine the `entity_id` via resolution (below). If no confident match, propose a new entity (Emerging status) — flag low-confidence matches for the user rather than guessing.
4. Append one event per fact to `_raw/<entity-id>/events.ndjson`, with `source` (named), `valid_from`, `recorded_at`, `confidence`, and `source_ref`. Use `supersedes` when correcting a prior event.
5. Re-materialize affected profiles. Update `index.md` and append a one-line entry to `log.md` (`## [YYYY-MM-DD] ingest | <source> → <entities touched>`).
6. Cascade: a single source may touch several profiles (the person, their org, a deal). Update all of them, and refresh typed edges.

### Resolve identity
- Prefer deterministic keys first: verified email, corporate domain, external CRM IDs.
- For fuzzy cases (name-only, personal email, "Acme" vs "Acme Inc."), score candidates; **do not auto-merge below the configured threshold** — queue for review.
- Record every merge/split as an event so it can be undone.

### Materialize (usually a deterministic tool, not you)
- Apply the declarative survivorship policy (`schema/ontology.seed.yaml → survivorship`) to select each displayed attribute's value.
- Write `profile.attributes.<attr>.selected_by` so every shown value is explainable.
- You (the LLM) may write the **narrative body** (synthesis, key facts, open questions) — that prose is itself recorded as an `inferred` event so it is reproducible and attributable.

### Lint (run on a schedule — not optional)
The dominant failure mode in production is **drift**: under-updated cross-references and stale claims. Run the health check (`entitymd lint`) regularly and act on it:
- schema integrity (required frontmatter present), staleness (oldest profiles vs newer contradicting facts), coverage gaps (entities mentioned but lacking a profile), orphan detection (no inbound edges), duplicate/near-duplicate entities (possible missed merges), overview/index drift.
- **Never delete files unilaterally.** Flag duplicates/orphans for approval. Do repair frontmatter when the correct value is certain. Log the lint pass to `log.md`.

### Query / answer
- Use the retrieval tier (search → expand one level → read only the needed section). Do **not** read whole profiles or grep the vault to find relevance; that is slow and token-expensive.
- Good answers (a comparison, a segment, an analysis) **SHOULD** be filed back as a derived concept so explorations compound.

## Ontology discipline

- Types (`Person`, `Organization`, `Opportunity`, `Industry`, …) and edge types (`works_at`, `champion_of`, `competitor_of`, …) come from `schema/ontology.seed.yaml`.
- In **Strict** mode (default for dashboard/graph-backing types) use only seed types. Never invent `Company`/`Business`/`Org` variants — that is the taxonomy-drift trap.
- In **Emergent** mode you may *propose* a new type, but write it to the `ontology_updates` queue (normalized, deduped against existing) for human promotion. Do not start using an unpromoted type in Strict-backed fields.

## Token hygiene
- Keep `index.md` a routing file (one line per concept). Prefer subagents / deterministic CLI calls for search so the orchestrator context stays clean. Re-read this file and `index.md` sparingly.

## Style
- Profiles are for humans and agents both: lead with a crisp synthesis, cite sources inline, keep prose minimal and factual, flag uncertainty explicitly. When facts conflict, show the conflict and the resolution, not a false certainty.
