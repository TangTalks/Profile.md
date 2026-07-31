# Analytics

## The rule
**Never compute analytics by scanning per-entity files.** Materializing one
Parquet (or Markdown) file per entity is the canonical way to *destroy* columnar
performance — the "small-files problem": per-file metadata and open overhead
dominate, scans crawl, and plain Parquet gives no ACID, schema evolution, or
time-travel.

## The projection (L4)
Project L0/L2 into a **single compacted columnar dataset**: one row per entity,
attributes flattened, partitioned by entity type. Query that, not the files.

- **Small / local:** DuckDB over a partitioned Parquet directory — embedded,
  serverless, zero infrastructure. This is what the reference `analytics.py` does
  (falling back to JSON when DuckDB isn't installed).
- **Warehouse scale / multi-writer:** graduate to a governed table format —
  **Apache Iceberg** or **Delta Lake** — for ACID, schema evolution, compaction,
  and time-travel.

The projection is a **pure derived artifact**: rebuildable from L0 at any time, so
it never becomes a second source of truth.

## What it powers
- **Descriptive:** segmentation, ICP fit, ACV, pipeline by stage, cohort/LTV.
- **Predictive:** propensity / best-time-to-reach models trained on the historical,
  resolved, bitemporal data L0 provides.
- **Prescriptive:** campaign/outreach scheduling as a mixed-integer program over the
  same table.

These are standard once the columnar tier exists — and near-impossible over a folder
of Markdown files, which is the whole point of separating L4 from L2.

## "Can't an LLM just make the Parquet?" — what's actually hard
LLM-extracting a *bounded* schema into columns and querying it with DuckDB is genuinely
easy — concede that. The hard parts are elsewhere: **defining and evolving the schema**
(it drifts), **extraction reliability/cost/non-reproducibility** (LLMs hallucinate, vary
run-to-run, and are bad at exact numbers — prefer deterministic parsers for structured
fields), **doing entity resolution first** (or "revenue by account" double-counts), and
**keeping the projection continuously in sync** with the log (CDC, late data, corrections,
erasure). Full treatment in [`faq-concepts.md`](faq-concepts.md).

## Medallion framing
L0 (raw) → L2 (curated golden record) → L4 (analytics) is exactly **bronze → silver
→ gold**. Entity.md's twist is that the silver layer is *also* a human/agent-legible
document, not just a warehouse table.

## Example (from the reference bundle)
`entitymd analytics ../examples` yields, e.g., `pipeline_amount_by_stage:
{Proposal: 135000}` — note the amount reflects the **human override** applied by
survivorship, not the stale Salesforce value, demonstrating provenance flowing all
the way to analytics.
