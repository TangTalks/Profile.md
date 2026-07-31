# Ontology & graph

## Taxonomy drift is the structural risk
An unconstrained LLM will emit `company`, `Company`, `Business`, and `Organization`
across runs, and `industry` / `sector` / `vertical` for the same concept. That makes
reliable dashboards impossible and fragments the graph. This is the single most-cited
failure in the Karpathy-thread production reports. Entity.md wants both dashboards
*and* auto-minted types (e.g. `Industry`), so it must govern the ontology.

## Three modes (after the Per-Entity Seeded Ontology pattern)
- **Strict** *(default for anything backing a dashboard or the graph)* — only seed
  types in [`../schema/ontology.seed.yaml`](../schema/ontology.seed.yaml) are allowed;
  unknown types are rejected/quarantined.
- **Emergent** — agents MAY *propose* new types, but each is normalized
  (case/synonym-folded, deduped against existing) and lands in an `ontology_updates`
  queue for human promotion. Free minting is not permitted. The example
  `industries/fintech` shows this: canonical `Fintech`, with `FinTech` / `Financial
  Technology` folded in.
- **Off** — untyped links only (plain OKF).

## Edges
Edges are expressed as Markdown links so OKF consumers see a graph, and typed with an
inline grammar that stays valid Markdown:

```markdown
- works_at [[organizations/acme-analytics]]     ← typed (edge_type = works_at)
- [Acme](organizations/acme-analytics.md)       ← untyped OKF-compatible fallback
```

The graph builder projects these plus structural edges (shared verified domain,
employment, deal membership) into a typed graph, validating edge types against the
ontology in Strict mode. The reference `graph.py` reports nodes, edges, orphans, and
ontology violations.

## GraphRAG
For questions that exceed a context window ("which accounts have a champion who
changed jobs this quarter?"), compute **communities** (e.g. Leiden) and hierarchical
community summaries, then retrieve over the graph + summaries rather than dumping
profiles. This is the [Microsoft GraphRAG](https://github.com/microsoft/graphrag)
architecture; Entity.md's contribution is that the nodes are resolved, provenanced,
human-legible entities rather than opaque extractions.

## Don't over-build the graph
Some practitioners ([trip2g](https://trip2g.com/)) argue a disciplined *read path*
(search → expand one level → read the needed section) obviates a typed graph for many
queries. Treat L3 as earned by real global-query needs, not built reflexively.
