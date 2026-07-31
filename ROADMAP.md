# Roadmap

Sequenced so each phase earns the next. The spine (Phase 0–1) must exist before the
headline use cases (graph, analytics, prediction) mean anything.

## Phase 0 — Spec + reference (this repo)
- [x] Spec v0.1 as an OKF superset ([`SPEC.md`](SPEC.md))
- [x] Schemas: record, profile frontmatter, edge; seed CRM ontology + survivorship
- [x] Worked example bundle (people / orgs / opportunities / industries + raw log)
- [x] Runnable reference impl: append log → resolve → materialize → lint → analytics
- [x] Reproducibility invariant enforced by lint; tests green

## Phase 1 — Resolution + provenance depth
- [ ] Probabilistic entity resolution (Splink/Zingg) with reversible merge/split
- [ ] Bitemporal ledger hardened; W3C PROV export
- [ ] Crypto-shred erasure + field-level classification/redaction
- [ ] CDC connectors (Gmail, one CRM) with idempotency + ordering

## Phase 2 — Graph + analytics
- [ ] Typed graph under governed ontology; Leiden communities; GraphRAG retrieval
- [ ] Hybrid retrieval tier (FTS5 + embeddings, CLI + MCP)
- [ ] Columnar gold table (DuckDB → Iceberg/Delta) with ICP / LTV / ACV / segmentation

## Phase 3 — Predictive / prescriptive + on-ramp
- [ ] Best-time-to-reach propensity models on the bitemporal history
- [ ] MIP campaign/outreach scheduling
- [ ] Hosted, no-terminal on-ramp for non-technical revenue teams

## Explicit non-goals
- Inventing a Markdown format (we conform to OKF).
- Treating git as the system of record (the log is; git optionally mirrors L2).
- Free-minting ontology types; computing analytics over per-entity files; shipping
  plaintext PII as an enterprise story.

## Open questions
See the end of [`docs/research-and-design-review.md`](docs/research-and-design-review.md):
naming, incumbent fast-follow risk, and where to draw the local-first ↔ hosted line.
