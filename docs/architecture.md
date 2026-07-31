# Architecture

Entity.md is five layers. The first is the source of truth; the rest are
derived and rebuildable. See [`../SPEC.md`](../SPEC.md) §3 for normative rules and
[`research-and-design-review.md`](research-and-design-review.md) for the rationale.

```
 SOURCES → L0 raw event log → L1 identity → L2 profile (.md) → L3 graph
                                                             → L4 analytics
```

## L0 — raw event log (source of truth)
Append-only, immutable, **bitemporal** events. Every assertion carries a named
`source`, an `assertion_type` (observed / inferred / human), a `valid_from` (world
time) and a `recorded_at` (system time). Corrections are new events that
`supersedes` old ones — nothing is ever edited or deleted (erasure = crypto-shred,
see [`security-and-privacy.md`](security-and-privacy.md)). Ingesting from Gmail /
CRM / vendors is a **change-data-capture** problem: idempotent, ordered, deduped.

## L1 — identity resolution
Maps raw records to **stable entity IDs** (deterministic keys first, then
probabilistic clustering). Independent of file paths; merges/splits are reversible
and themselves recorded as events. See [`entity-resolution.md`](entity-resolution.md).

## L2 — the profile (.md)
A **pure projection**: the golden record produced by applying declarative
survivorship rules to L0, rendered as an OKF-conformant Markdown file. This is the
human/agent trust surface. It is never hand-edited as truth — a human edit is a
high-priority L0 event, then re-projected. **Invariant:** delete every profile,
re-run `materialize`, and the files return byte-identical.

## L3 — the typed graph
Typed edges (from in-file wikilinks + structural signals) under a **governed
ontology**, with community detection for GraphRAG over data exceeding a context
window. See [`ontology-and-graph.md`](ontology-and-graph.md).

## L4 — columnar analytics
A single compacted columnar table (DuckDB/Parquet → Iceberg/Delta at scale),
**never** a scan over per-entity files. See [`analytics.md`](analytics.md).

## Two rules that keep it sound
1. **L2 is a projection, never a source of truth** (fixes the dual-write / consistency trap).
2. **Analytics reads a compacted table, never per-entity files** (fixes the small-files problem).

## Deterministic core, LLM for judgment
Do the high-volume, boring work — CDC intake, validation, resolution blocking,
survivorship, edge extraction, projection, lint — in deterministic code. Reserve the
LLM for reading unstructured sources, proposing edits (as events), disambiguating
hard matches, and writing profile prose. This is cheaper, reproducible, and auditable.

## Can Entity.md replace a CRM's data infrastructure?

**The record layer: yes, over time. The application layer: no, not as designed.** A CRM is
two things bundled together:

1. **Customer data infrastructure** — the object store (contacts, accounts, deals, fields),
   its history, and the reporting source. Entity.md is built to be exactly this, and is
   arguably *better* at it than incumbents: multi-source by design, per-field provenance,
   bitemporal history, agent-legible, portable. This is the part it can replace.
2. **A transactional workflow application** — many concurrent users writing in real time,
   RBAC/permissions, automation and triggers, approval flows, SLAs, a UI, a third-party app
   ecosystem, compliance certifications. Entity.md has none of this: it is an
   async-projection substrate, not an OLTP system. Replacing this half means building a
   product on top — a transactional service that owns writes, with the log staying
   authoritative (our design permits this precisely *because* the profile is a projection,
   not the store).

The realistic adoption path is therefore staged: **(a)** near term, a *sidecar
context/system-of-record layer* feeding AI agents alongside the existing CRM; **(b)** for
solo operators and small teams (roughly 1–5 users — the markdown-CRM niche), the full
system of record; **(c)** long term, a *headless CRM data layer* underneath a workflow
application. And a sober note on moats: what keeps Salesforce in place is workflow,
ecosystem, and compliance — not storage. Entity.md competes with the part of the CRM that
is weakest (the data layer), not the part that is stickiest.
