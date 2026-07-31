# Entity.md Specification — v0.1 (draft)

**Status:** Draft · **Date:** 2026-07-05 · **Conformance base:** [OKF v0.1](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md)

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are used per [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

---

## 1. Scope and design goals

Entity.md specifies how to represent a set of business entities (people, organizations, opportunities, and related types) as a directory of Markdown files that are:

- **Legible** to humans and LLM agents without special tooling;
- **Reproducible** — every rendered profile is a deterministic projection of an immutable event log;
- **Provenanced** — every displayed attribute traces to a named source, a timestamp, and an assertion type, with prior values preserved;
- **Interoperable** — every entity file is a valid OKF Concept;
- **Analyzable** — the same data projects losslessly into a columnar table for analytics.

Non-goals: Entity.md does not mandate a storage engine, a transport, a UI, or a specific LLM. It does not define the ML models used for prediction. It does not replace a warehouse; it defines what feeds one.

### 1.1 Terminology (normative)

These two terms are deliberately distinct and MUST NOT be used interchangeably:

- **Entity** — the resolved real-world *subject* (a person, organization, opportunity), identified by a stable `entity_id`. Entities are what the event log describes, what resolution merges/splits, what the graph links, and what analytics counts. An entity cannot be deleted by deleting a file.
- **Profile** — the L2 Markdown *document* that presents an entity: a materialized, provenanced projection of the entity's events. One entity has exactly one profile; a profile can be deleted and rebuilt from L0 at any time (Invariant P1).

Shorthand: *the entity is the thing; the profile is the document about the thing.* When this spec says "edit," "materialize," "render," or "delete," it is talking about profiles; when it says "resolve," "merge," "link," or "count," it is talking about entities.

## 2. Relationship to OKF (normative)

A Entity.md **Bundle** is an OKF Knowledge Bundle. Therefore:

- The unit of knowledge is a **Concept**: one Markdown file. Its **Concept ID is its path minus `.md`** (e.g. `people/jane-rivera` ). (OKF §identity.)
- Each Concept **MUST** carry YAML frontmatter with a `type` field (OKF's single required field).
- Consumers **MUST** tolerate unknown `type` values, unknown frontmatter keys, and dangling links (OKF's permissive-consumption rule).
- `index.md` and `log.md` retain their OKF meanings (directory catalog; append-only human-readable history).

Entity.md then **adds** requirements that OKF lists as non-goals. All Entity.md-specific frontmatter keys are namespaced under `profile:` so that generic OKF consumers ignore them safely. A Entity.md file opened by an OKF-only tool degrades to a readable Concept; opened by a Entity.md tool, its provenance and graph become machine-usable.

## 3. Layers (normative model)

An implementation **MUST** distinguish, at least logically, these layers:

| Layer | Name | Mutability | Role |
|---|---|---|---|
| L0 | Raw event log | append-only, immutable | source of truth |
| L1 | Identity | derived, revisable | maps raw records → stable entity IDs |
| L2 | Profile (`.md`) | **projection only** | golden record + trust surface |
| L3 | Graph | derived | typed edges, communities, GraphRAG |
| L4 | Analytics | derived | compacted columnar table |

**Invariant P1 (reproducibility).** Deleting all of L2–L4 and rebuilding from L0 + configuration (survivorship rules, ontology, resolution decisions) **MUST** reproduce byte-stable profiles (modulo explicitly non-deterministic fields such as render timestamps, which **MUST** be excluded from the diff).

**Invariant P2 (no in-place truth).** Tools and agents **MUST NOT** treat hand-edits to L2 files as authoritative. A human or LLM edit **MUST** be recorded as an L0 event (assertion type `human` or `inferred`) and then re-projected.

## 4. The raw event log (L0)

### 4.1 Storage
Events **MUST** be stored append-only. Reference layout: one directory per entity under `_raw/<entity-id>/`, containing newline-delimited JSON (`events.ndjson`) and/or one JSON file per event (`NNNN-<slug>.json`). Implementations **MAY** use a database instead, provided P1/P2 hold.

### 4.2 Event schema (see [`schema/record.schema.json`](schema/record.schema.json))
Each event is an object with at least:

| Field | Req | Meaning |
|---|---|---|
| `event_id` | MUST | globally unique, stable |
| `entity_id` | MUST | the resolved entity this event is about (see §6) |
| `attribute` | MUST | dotted path of the asserted attribute, e.g. `title`, `email`, `employment.company` |
| `value` | MUST | the asserted value (JSON scalar or object) |
| `source` | MUST | **named** origin, e.g. `gmail`, `salesforce`, `clearbit`, `human:sam`, `llm:claude` |
| `assertion_type` | MUST | one of `observed` (a source stated it), `inferred` (an LLM/derived judgment), `human` (a person asserted/overrode) |
| `valid_from` | MUST | **valid time**: when the fact became true in the world (ISO-8601) |
| `valid_to` | MAY | when it stopped being true (`null`/absent = still true) |
| `recorded_at` | MUST | **transaction time**: when the system learned it (ISO-8601) |
| `confidence` | SHOULD | 0–1 |
| `supersedes` | MAY | `event_id`(s) this correction replaces |
| `source_ref` | SHOULD | stable pointer to the raw source (message id, URL, file) |

The pair (`valid_*`, `recorded_at`) makes the log **bitemporal**: implementations **MUST** be able to answer "what did we believe about attribute A at transaction time T" and "what was A's value as of valid time V." A single git commit timestamp is **NOT** sufficient and **MUST NOT** be the only temporal record.

### 4.3 Immutability & erasure
Events **MUST NOT** be edited or deleted in normal operation. Legal erasure (GDPR/CCPA) **MUST** be implemented as **crypto-shredding**: encrypt per-subject payloads with a per-subject key and delete the key to render the data unrecoverable, preserving the log's structural integrity and the provenance chain. See [`docs/security-and-privacy.md`](docs/security-and-privacy.md).

## 5. Survivorship — materializing L2 from L0 (normative)

The displayed value of each attribute in a profile **MUST** be produced by a **declarative, per-attribute survivorship policy**, not by free-text editing. A policy is an ordered set of rules over the attribute's events; the first satisfied rule wins. Reference policy grammar (see [`schema/ontology.seed.yaml`](schema/ontology.seed.yaml)):

```yaml
survivorship:
  default: { strategy: most_recent_valid, tie_breaker: highest_confidence }
  attributes:
    job_title:                                     # frontmatter `title` = display name;
      - prefer: { assertion_type: human }          # a person's job title is `job_title`.
      - prefer: { source: linkedin }               # a human override always wins; else the
        strategy: most_recent_valid                # freshest LinkedIn value; else the
      - strategy: highest_confidence                # highest-confidence vendor.
    email:
      strategy: most_recent_valid
      require: { assertion_type: [observed, human] } # never infer an email
```

Because L2 is a deterministic function of L0 + policy, the profile is reproducible (P1) and every displayed value is explainable ("shown because rule R selected event E from source S").

## 6. Identity & entity resolution (L1, normative)

- Every entity **MUST** have a **stable `entity_id`** independent of any single source key or file path (a UUID or a minted slug that survives renames). The Concept ID (file path) **MAY** be a human-friendly alias but **MUST NOT** be the identity of record.
- Resolution **MUST** be explicit: implementations combine deterministic keys (verified email, domain, external IDs) with probabilistic matching (e.g. Fellegi–Sunter via Splink/Zingg) to cluster raw records into entities.
- Merge and split **MUST** be reversible and recorded as L0 events (`assertion_type: inferred` or `human`), so a wrong merge can be undone without losing history.
- Aliases, match keys, and merge decisions live in `profile:identity` frontmatter and/or a sidecar; see [`docs/entity-resolution.md`](docs/entity-resolution.md).

## 7. The profile file (L2, normative)

### 7.1 Frontmatter (see [`schema/profile.frontmatter.schema.json`](schema/profile.frontmatter.schema.json))

```yaml
---
type: Person                       # OKF-required. One of the ontology's entity types.
title: Jane Rivera                 # OKF-recommended.
profile:
  id: per_01HZX…                   # stable entity_id (§6)
  identity:
    emails: [jane@acme-analytics.com]
    aliases: ["Jane D. Rivera", "J. Rivera"]
    match_keys: { primary_email: jane@acme-analytics.com }
  status: established              # lifecycle: emerging | established | stale | merged
  confidence: 0.86                 # rolled-up confidence of the golden record
  sources: [gmail, salesforce, clearbit]   # named sources contributing
  attributes:                      # per-attribute provenance for the DISPLAYED value
    job_title:                     # (frontmatter `title` above is the display name)
      value: "VP, Data Platform"
      source: linkedin
      assertion_type: observed
      valid_from: 2026-03-01
      recorded_at: 2026-03-04
      confidence: 0.9
      selected_by: "rule: prefer linkedin, most_recent_valid"
  updated_at: 2026-07-05T00:00:00Z
---
```

- `type` and `title` satisfy OKF. All Entity.md fields are under `profile:`.
- `profile.attributes` records, for each surfaced attribute, *why this value is shown* — the resolved provenance. Full history lives in L0; this is the selected head.

### 7.2 Body
The body is freeform Markdown and **SHOULD** prefer structural elements (headings, tables) per OKF. Recommended sections: a one-paragraph synthesis, `## Key facts`, `## Relationships`, `## Timeline` (a human-readable digest of L0), `## Open questions`. Agents own the prose; humans read it.

### 7.3 Typed relationships (edges in-file)
Edges **MUST** be expressed as Markdown links so OKF consumers see a graph, and **SHOULD** be typed using an inline grammar that remains valid Markdown:

```markdown
- works_at [[organizations/acme-analytics]]        <!-- typed edge -->
- champion_of [[opportunities/acme-expansion-2026h2]]
- [Acme Analytics](organizations/acme-analytics.md)  <!-- untyped OKF-compatible link -->
```

The relation label before a `[[wikilink]]` is the `edge_type`. A bare link is an untyped `relates_to`. Edge types **MUST** come from the governed ontology (§8) when in Strict mode.

## 8. Ontology & graph (L3, normative)

- Entity types and edge types **MUST** be governed by a versioned ontology ([`schema/ontology.seed.yaml`](schema/ontology.seed.yaml)) operating in one of three modes (after the Per-Entity Seeded Ontology pattern):
  - **Strict** — only seed types are allowed; unknown types are rejected or quarantined. Required for any type that backs a dashboard or the graph analytics.
  - **Emergent** — new types MAY be proposed by agents but **MUST** be normalized (case/synonym-folded) and land in an `ontology_updates` queue for review before promotion. Free minting is **NOT** permitted.
  - **Off** — no typing; untyped links only.
- The graph builder projects in-file typed edges (§7.3) plus structural edges (shared verified email domain, employment, deal membership) into a graph. It **SHOULD** compute communities (e.g. Leiden) and community summaries to support GraphRAG over data exceeding a context window.
- Auto-minting entity types (e.g. `Industry`) **MUST** go through Emergent-mode normalization; it **MUST NOT** produce uncontrolled synonyms (`industry`/`Industry`/`sector`/`vertical`). See [`docs/ontology-and-graph.md`](docs/ontology-and-graph.md).

## 9. Analytics projection (L4, normative)

- Analytics **MUST NOT** be computed by scanning per-entity files at query time. Implementations **MUST** project L0/L2 into a **compacted columnar dataset** (Parquet partitioned by entity type, read via DuckDB; or an Iceberg/Delta table) and query that. This avoids the small-files problem and gives ACID/schema-evolution/time-travel where the table format supports it.
- The projection is a pure derived artifact (rebuildable from L0). See [`docs/analytics.md`](docs/analytics.md).

## 10. Retrieval (informative but recommended)

- For bundles beyond a few hundred entities, a flat `index.md` is insufficient. Implementations **SHOULD** provide hybrid retrieval (BM25/FTS + embeddings, reciprocal-rank-fused, optional rerank) exposed as a CLI and/or MCP server, with `index.md` reduced to a routing catalog. See [`docs/retrieval.md`](docs/retrieval.md).

## 11. Reserved files

- `index.md` — catalog of concepts (OKF). At scale, a routing file + per-segment sub-catalogs.
- `log.md` — append-only, human-readable bundle history (OKF). Structured, machine-parseable L0 lives under `_raw/`; `log.md` is the digest.
- `_raw/` — the L0 event log (Entity.md addition).
- `CLAUDE.md` / `AGENTS.md` — the agent schema (maintenance instructions).

## 12. Conformance

An implementation is **Entity.md v0.1 conformant** if: (a) every entity file is a valid OKF Concept; (b) P1 and P2 hold; (c) L0 events carry bitemporal fields and named sources per §4; (d) displayed attribute values are produced by declarative survivorship per §5; (e) entity IDs are stable and independent of file paths per §6; (f) ontology governance per §8 is enforced for dashboard/graph-backing types; (g) analytics are computed on a columnar projection per §9.

A **profile-lite** conformance level omits (f) and (g) and is intended for single-user, small-tenant, local-first use.

## 13. Versioning

This spec is versioned independently of any bundle. Bundles **SHOULD** record the spec version in a top-level `entity.md` bundle manifest or in `index.md` frontmatter (`profile_spec: "0.1"`). Breaking changes increment the minor version until 1.0.

---

*See [`docs/research-and-design-review.md`](docs/research-and-design-review.md) for the rationale behind every normative choice here, and [`docs/okf-interop.md`](docs/okf-interop.md) for the exact OKF mapping.*
