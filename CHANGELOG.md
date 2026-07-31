# Changelog

All notable changes to the spec and reference implementation. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/); the spec version is independent of any
bundle.

## [0.1.0] — 2026-07-05
### Added
- Initial **Entity.md specification v0.1** as a strict superset of OKF v0.1.
- Five-layer model (raw log → identity → profile → graph → analytics) with
  reproducibility (P1) and no-in-place-truth (P2) invariants.
- Bitemporal, append-only event log; three assertion types; declarative per-attribute
  survivorship; stable entity IDs; governed three-mode ontology; columnar analytics
  projection; crypto-shred erasure design.
- JSON Schemas: `record`, `profile.frontmatter`, `edge`; seed CRM ontology +
  survivorship policy.
- Worked example bundle (Jane Rivera / Acme Analytics / expansion opportunity /
  Fintech) driven entirely from a raw event log.
- Python reference implementation: `records`, `resolve`, `materialize`, `graph`,
  `analytics`, `lint`, `cli`; tests; CI.
- Docs: research & design review, architecture, provenance, entity resolution,
  ontology & graph, analytics, retrieval, OKF interop, security & privacy, prior-art
  comparison, naming.

### Added (2026-07-05, docs update)
- `docs/landscape-deep-dive.md` — detailed profiles + comparison of Aakeeo, Januszczak,
  OKF, brain.md, with a data-integration cross-cut and traction numbers.
- `docs/markdown-crm-tradeoffs.md` — is a markdown CRM a good idea? (with the corrected
  reading of the Ask HN thread: 1 point / 1 comment).
- `docs/data-integration.md` — the multi-source / data-lake thesis and its CDP caveat.
- `docs/faq-concepts.md` — declarative survivorship, bitemporality, columnar analytics,
  and OKF conformance explained (conceding what's easy, sharpening what's hard).
- `docs/naming.md` — 10 stack-ranked name candidates (top: Entity.md, Dossier.md).

### Changed (2026-07-05)
- **Renamed the project from `Profile.md` to `Entity.md`** across the spec, docs, and
  reference implementation (package `profilemd` → `entitymd`, CLI `entitymd`). The rendered
  per-entity document is still called a "profile"; its metadata lives in the `profile:`
  frontmatter block. Reference impl re-verified green (lint + tests) after the rename.
- `docs/data-integration.md` — added a concrete **connector + staging** design
  (stage → review → commit), generalizing the Januszczak pattern into a provenance-native
  ingestion pipeline.
- `docs/use-cases.md` — new: cited, critical assessment of information retrieval,
  recommendations/lookalike audiences, next-best-action, and 10 other use cases.

### Changed (2026-07-05, terminology + pipeline pass)
- **Terminology made explicit and normative** (SPEC §1.1, README, GLOSSARY): *entity* = the
  resolved real-world subject with a stable ID; *profile* = the L2 Markdown document about
  it (a rebuildable projection). The two are intentionally distinct, not interchangeable;
  sloppy usages fixed (e.g., the graph links *entities*, not profiles).
- **Ingestion pipeline simplified** (`docs/data-integration.md`): now presented as
  `source → raw data (lake) → cleaned & standardized → best selection + fact extraction →
  materialized presentation`, with connector/CDC mechanics folded into stage 1 and the
  human-review trust gate folded into stage 3 as policy.
- `docs/architecture.md` — new section: *Can Entity.md replace a CRM's data
  infrastructure?* (record layer: yes over time; workflow/application layer: no as designed).
- `docs/faq-concepts.md` — new explainer: *Why doesn't better data solve causal-inference
  problems?* (counterfactuals, selection/confounding, feedback loops, what fixes it).
- `docs/use-cases.md` — added *(1b) Personalized outreach drafting* as a first-class use
  case (drafting = retrieval/grounding, which the substrate improves; measuring which
  message converts = causal, which needs experiments).

### Known limitations
- `resolve.py` is a demonstration stub, not a production matcher.
- No CDC connectors, no hybrid retrieval tier, no Iceberg/Delta backend yet (see
  [`ROADMAP.md`](ROADMAP.md)).
- Project name is a placeholder pending the rename recommended in
  [`docs/naming.md`](docs/naming.md).
