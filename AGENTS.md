# AGENTS.md

This bundle is maintained according to the Entity.md specification. The full agent maintainer schema lives in [`CLAUDE.md`](CLAUDE.md) — read it before making changes. It applies to any agent (Codex, Claude Code, OpenCode, etc.), not just Claude.

**Non-negotiable rule:** profile `.md` files are *projections* of the append-only event log under `_raw/`. Never hand-edit a profile as if it were the source of truth. To change what a profile says, append an event to `_raw/<entity-id>/events.ndjson` and re-materialize. See [`SPEC.md`](SPEC.md) §3 (Invariants P1, P2).

Key references:
- [`SPEC.md`](SPEC.md) — the normative format.
- [`CLAUDE.md`](CLAUDE.md) — how to ingest, resolve, materialize, and lint.
- [`schema/ontology.seed.yaml`](schema/ontology.seed.yaml) — allowed entity/edge types and survivorship rules.
