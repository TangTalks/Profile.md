# Glossary

**Assertion type** — the nature of an event: `observed` (a source stated it),
`inferred` (a derived/LLM judgment), or `human` (a person asserted/overrode).

**Bitemporal** — carrying two independent time axes: *valid time* (when a fact was
true in the world) and *transaction time* (when the system recorded it).

**Bundle** — a directory of profiles; an OKF Knowledge Bundle.

**Concept / Concept ID (OKF)** — one Markdown file; its ID is the file path minus
`.md`.

**Crypto-shredding** — honoring erasure by deleting a per-subject encryption key,
tombstoning the data while preserving log structure.

**Entity** — the resolved real-world subject (person, organization, opportunity) with a
stable `entity_id`. The thing the log describes, the graph links, and analytics counts.
Distinct from its *profile* (the document about it).

**Entity resolution (ER)** — deciding which raw records refer to the same real-world
entity (deterministic + probabilistic matching).

**Event (L0)** — one immutable, bitemporal assertion about one attribute of one
entity. The source of truth.

**Golden record** — the single materialized, best-value view of an entity, produced
from many sources by survivorship rules.

**GraphRAG** — retrieval that uses an entity graph and community summaries, for
questions that exceed a context window.

**Materialize** — project the event log (L0) into a profile (L2) via survivorship.

**Medallion (bronze/silver/gold)** — raw → curated → analytics layering; Entity.md's
L0 → L2 → L4.

**OKF** — [Open Knowledge Format](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md),
the Markdown+frontmatter interchange standard Entity.md extends.

**Ontology mode** — Strict (seed types only), Emergent (propose→normalize→promote),
or Off (untyped).

**Profile (L2)** — the materialized, human/agent-legible entity document. A pure
projection, never hand-edited as truth.

**Projection** — a derived, rebuildable view; deleting it and recomputing from L0
reproduces it.

**Provenance / lineage** — the traceable record of which source asserted which value,
when, and how conflicts were resolved.

**SCD Type 2** — slowly-changing-dimension pattern that versions rows over time;
Entity.md's log is a bitemporal generalization.

**Survivorship** — the declarative, per-attribute rules that pick the displayed value
from competing events.
