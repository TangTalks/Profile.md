# Prior-art comparison

Entity.md is a CRM-specific instance of a widely-published pattern. Being explicit
about that is what makes the project credible. Full analysis and citations are in
[`research-and-design-review.md`](research-and-design-review.md); this is the quick map.

## The Markdown-KB / LLM-wiki lineage

| Project | Data model | What Entity.md adds |
|---|---|---|
| [Karpathy LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) | raw → wiki → schema; ingest/query/lint | a CRM domain model + a real data spine |
| [OKF v0.1 (Google)](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md) | dir of Markdown; path = concept id; one required `type`; untyped links; optional `log.md` | provenance-as-data, versioning, resolution, typed edges, analytics (all OKF non-goals) |
| [brain.md / projectbrain.md](https://github.com/mindmuxai/brain.md) | `compiled_truth` + append-only `timeline`, atomic writes; categories incl. `person` | same split, for resolved CRM entities; bitemporal + queryable |
| [Basic Memory](https://github.com/basicmachines-co/basic-memory) | Markdown SoT; SQLite index; typed `relation_type [[Target]]`; categorized observations | cross-source resolution, provenance ledger, analytics |
| [expo-llm-wiki / core-okf](https://github.com/equationalapplications/expo-llm-wiki) | SQLite; `source_type` (immutable vs mutable); seeded ontology (Strict/Emergent/Off); `okf_type`; edges | cross-source resolution, bitemporal ledger, analytics; a graph query surface |
| [Graphiti / Zep](https://github.com/getzep/graphiti), [Cognee](https://github.com/topoteretes/cognee) | bitemporal knowledge graph; facts invalidated not deleted; episodes = provenance | human-legible, git-native, OKF-interoperable surface (borrow their temporal model) |
| [qmd](https://github.com/tobi/qmd) | local BM25 + vector + rerank over Markdown | a retrieval tier to *use*, not rebuild |

## The Markdown-CRM instances (direct precedents)

- **[Aakeeo — "Your CRM Is a Folder of Markdown Files"](https://www.aakeeo.com/blog/llm-wiki-crm)** (`Aakeeo/llm-wiki-crm`): the closest artifact — contacts/companies/deals/interactions folders, YAML frontmatter, `[[wikilinks]]`, `CLAUDE.md` brain, git history, Dataview dashboards. **Mutates files in place; no immutable log, no analytics, no formal lineage** — exactly Entity.md's delta.
- **[Januszczak — "A Markdown-Native CRM for the Agent Era"](https://januszczak.org/lab/crm-llm/)** (`jjanuszczak/crm-llm`): vault as system-of-record with staged ingestion and an observed/inferred/staged/durable distinction — already reaching for the provenance layer.
- **[Ask HN: Is a purely Markdown-based CRM a terrible idea?](https://news.ycombinator.com/item?id=47721153)** — note: this thread drew only 1 point / 1 comment; the real discussion is around the Karpathy gist and a ~260-pt Show HN. See [`markdown-crm-tradeoffs.md`](markdown-crm-tradeoffs.md).

For full per-project profiles, traction numbers, and the data-integration analysis, see [`landscape-deep-dive.md`](landscape-deep-dive.md).

## The disciplines it re-implements (adopt, don't reinvent)

Master Data Management (golden record + survivorship), entity resolution (Fellegi–Sunter / [Splink](https://moj-analytical-services.github.io/splink/)), bitemporal SCD-2, event sourcing / CQRS / Kappa, [W3C PROV](https://www.w3.org/TR/prov-overview/), medallion / lakehouse (Iceberg/Delta/DuckDB), [Microsoft GraphRAG](https://github.com/microsoft/graphrag). See the review for how each maps.

## Bottom line

The Markdown format and the "agent-readable profile" are **not** novel. Entity.md's whitespace is the CRM-grade data-engineering layer no one in this list has assembled: **cross-source entity resolution + immutable bitemporal provenance + columnar analytics**, exposed through a human-legible, OKF-conformant surface.
