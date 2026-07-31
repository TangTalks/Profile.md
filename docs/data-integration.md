# Data integration — the multi-source thesis

You're right on two counts, and this doc records why — because it's one of your strongest
differentiators *and* where the competition actually is.

## 1. Integration is CRM's core value, and the LLM-wiki cohort mostly skips it

Salesforce's moat is not its object model; it's the integration surface — hundreds of
connectors and a third-party app ecosystem that pull every tool's data into one place. Any
serious CRM idea has to ingest and reconcile **disparate sources and data types**: email,
calendars, call transcripts, CRM exports, enrichment vendors, support tickets, product
usage, billing.

Of the LLM-wiki-style projects, **only Januszczak's `crm-llm` treats multi-source
integration as central** (Gmail/Calendar/Drive/Granola/WhatsApp/Google Tasks/Readwise,
via a stage → review → commit ETL). Aakeeo is manual file-drop ("no API calls to external
services"); brain.md is repo-internal by design; OKF is a *format* for exchange, not an
integrator (one demo BigQuery producer). So **no popular project has built productized,
provenance-preserving, analytics-ready integration** — genuine whitespace, and it
validates your data-lake instinct.

## 2. Store raw records lake-style, process offline — this is the right shape

Your intuition — land raw records from every source in an unstructured/semi-structured
store, then run offline processes to resolve, materialize, graph, and analyze — is exactly
the **medallion / lakehouse** pattern (bronze → silver → gold) and the **event-sourcing +
CDC** pattern, applied to CRM. It's correct because:

- **Schema-on-read for ingestion.** Sources disagree on shape; landing raw (bronze) lets you ingest anything now and impose structure later, without lossy up-front normalization.
- **Provenance is preserved by construction.** If the raw record is immutable and kept, every downstream value can point back to it — the thing incumbents throw away when they overwrite a golden record.
- **Offline/asynchronous processing** is where resolution, survivorship, graph, and analytics belong — they're too expensive and too judgment-heavy to do synchronously at write time.

In Entity.md terms, the "data lake of raw records" is **L0** (`_raw/` event log) and the
"offline processes" are **L1–L4**. See [`architecture.md`](architecture.md).

## 3. The honest caveat: on integration you compete with CDPs, not hobby repos

Landing many sources into one store and reconciling identity is precisely what **Customer
Data Platforms** (Segment, RudderStack, Hightouch/Census reverse-ETL) and **Salesforce
Data Cloud** already do. So "integrate everything into one lake" is *table stakes*, not a
moat — the hard, expensive part (connectors, CDC, identity stitching) is a solved,
commoditized-but-nontrivial industry.

Your differentiation is **not** "we integrate sources" (everyone does) — it's **what you
produce from the integrated data**: a *visible-provenance*, *agent-legible*, *portable*
golden record with a queryable lineage ledger, rather than an opaque warehouse table or a
vendor-locked profile. Integrate like a CDP; *surface* like nothing else.

## 4. Implementation reality (so the thesis survives contact with data)

- **Ingestion is CDC, not "scripts."** Pulling changes from Gmail/CRM/vendors means idempotency, ordering, dedupe, and late-arriving data. Budget for it.
- **Raw ≠ unstructured-only.** "Data lake" is right for *landing*, but you still need per-source adapters that tag each record with `source`, `assertion_type`, `valid_from`, and a `source_ref`, or provenance degrades to "we have a pile of JSON."
- **Integration precedes resolution precedes analytics.** You can't compute "revenue by account" until identity is resolved across sources; you can't resolve until sources are landed with keys. Sequence L0 → L1 → L4 accordingly.
- **Connectors are a long tail.** The Salesforce ecosystem is hundreds of integrations maintained for years. Start with the 3–4 that matter (email, calendar, one CRM, one enrichment vendor) and treat the rest as roadmap — don't imply parity with a CDP's connector catalog on day one.

**Bottom line:** multi-source integration into a raw lake with offline processing is both
correct and under-served by the markdown-wiki cohort — lean into it. Just position it
honestly: the integration is table stakes borrowed from CDPs; the provenance-first,
agent-legible *output* is the part that's yours.

---

## Concrete design: the ingestion pipeline

The pipeline is four arrows:

```
 SOURCE  ──▶  RAW DATA        ──▶  CLEANED &            ──▶  BEST SELECTION +      ──▶  MATERIALIZED
              (data lake)          STANDARDIZED               FACT EXTRACTION            PRESENTATION
              immutable            candidate events in        resolve identity ·         entity file (L2) ·
              payloads,            the standard schema        pick winning values        graph (L3) ·
              schema-on-read                                  (conflict resolution) ·    analytics (L4)
                                                              derive facts
```

This is the medallion bronze → silver → gold pattern with a trust gate; each stage has a
small number of non-negotiable details:

**1. Source → raw data (the lake).** Connectors pull incrementally from each source (email,
calendar, CRM, enrichment vendors, transcripts — an MCP server can be a connector) and land
payloads *immutably* under `_raw/_landing/<source>/…`, schema-on-read. The unglamorous
requirements live here: a per-source **cursor** (resume after failure), **idempotent** pulls
(dedupe by `source_ref`/content hash), and carrying the **source's own event time** so
ordering survives. Skimp on these and provenance degrades to "a pile of JSON."

**2. Cleaned & standardized.** Per-source adapters turn raw payloads into **candidate
events** in the standard schema (`attribute`, `value`, named `source`, `assertion_type`,
`valid_from`, `recorded_at`, `confidence`, `source_ref`). **Deterministic parsers for
structured payloads** (CRM columns, calendar attendees, vendor JSON); the **LLM only for
unstructured text** (email bodies, transcripts), whose outputs are tagged `inferred`.

**3. Best selection + fact extraction.** Identity resolution assigns each event to a stable
entity; **declarative survivorship picks the winning value per attribute** (the conflict
resolution); derived facts (revenue rollups, engagement aggregates) are computed. **The
trust gate lives inside this stage:** by policy, high-confidence `observed` facts from
trusted sources commit automatically, while changes to protected fields (email, deal
`amount`, `stage`), new entities, and merges are **staged for human review** with a dry-run
diff of what would change on the entity's file:

```json
{ "change_id": "chg_01J…", "source": "clearbit", "proposed_entity_id": "per_jane",
  "diff": "job_title: 'VP, Data Platform' → 'SVP, Data' (would win survivorship)",
  "review_status": "pending" }
```

This is the Januszczak `crm-llm` lesson — *ingestion never rewrites the record blindly* —
kept as a policy inside the stage rather than a separate pipeline step. A reviewer's edit is
itself a `human` event; approvals are logged for audit.

**4. Materialized presentation.** Committed events append to **L0** (append-only — the
system of record); the affected profiles re-materialize (**L2**), and the graph and
analytics refresh (**L3/L4**). Source deletes become superseding/tombstone events, never
hard deletes (erasure = crypto-shred, per
[`security-and-privacy.md`](security-and-privacy.md)). Provenance is unbroken: displayed
value → survivorship rule → event → raw payload.

### Status & honest scope

This is a **design (roadmap Phase 1)**, not implemented in the v0.1 reference. Start with the
four connectors that matter — **email, calendar, one CRM, one enrichment vendor** — and treat
the rest as a long tail. Building and maintaining a broad connector catalog is exactly the
CDP/Salesforce moat; don't imply parity on day one. The differentiator remains the
provenance-native staging + the legible output, not the length of the connector list.
