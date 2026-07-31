# Entity.md — Research & Design Review

*A deep academic, technical, and market review of the "Entity.md" concept: an LLM-legible, provenance-backed, per-entity knowledge base for CRM / sales / marketing.*

**Status:** Design review, v1.0 · **Date:** 2026-07-05 · **Verdict:** Promising and *directionally* correct, but the novel surface is thin and three hard problems are currently assumed away. Adopt the emerging standard (OKF), win on data-engineering rigor, and rename (done: *Profile.md* → *Entity.md*).

---

## 1. Executive summary

Entity.md proposes one Markdown file per business entity (contact, account, deal, …) as a human- and LLM-legible **materialized profile**, sitting on top of an **append-only, immutable log of raw record updates** (provenance / lineage, SCD Type 2-style), with asynchronous jobs that (a) build a **graph** linking entities and minting new entity types, and (b) project entity data into **Parquet** for analytics and predictive/prescriptive workloads. The headline consumer is an AI agent.

The instinct is good and the timing is right. But three findings should reshape the plan:

1. **The concept is largely already published and shipped.** Karpathy's "LLM Wiki" (Apr 2026) specifies the exact three-layer pattern (raw → wiki → schema). At least two people applied it to CRM before you — **Aakeeo's "Your CRM Is a Folder of Markdown Files"** (`llm-wiki-crm`, with contacts/companies/deals/interactions folders and a `CLAUDE.md` brain) and **John Januszczak's `crm-llm`**. Google shipped **Open Knowledge Format (OKF) v0.1** (Jun 2026) — a vendor-neutral spec for "a directory of Markdown files with YAML frontmatter" for agents. **brain.md / projectbrain.md** ships a `compiled_truth` + append-only `timeline` split that is almost exactly your "profile + provenance log." The Markdown-file format and the "agent-readable profile" idea are *not* the novel part.

2. **Your genuine whitespace is the data-engineering layer, and it is exactly the part the design hand-waves.** None of the shipped Markdown-CRM projects implements cross-source **entity resolution**, an immutable **bitemporal** provenance ledger that is both diffable *and* queryable, or a **columnar analytics** tier. Those three are what make Entity.md more than "nicer formatting on a folder of notes." They are also genuinely hard and mostly missing from the current description.

3. **The original name was compromised — now fixed.** The initial name *Profile.md* read as *Medical Doctor* and collided with live healthcare brands (`profilemd.com`, `profilemd.health`); the `profile.md` domain was taken. The project has been **renamed to Entity.md**, a descriptive `*.md` convention name. ("Entity" is itself generic, so it's fine as a format name but not a defensible trademark — clear a distinct brand before commercializing; see [`naming.md`](naming.md).)

Net: this is worth building, but as **a thin, opinionated, CRM-specific superset of OKF** whose moat is provenance + resolution + analytics — not as a new Markdown format. The rest of this document argues each of these points and proposes a corrected architecture, with pros and cons.

---

## 2. The idea, restated faithfully

To critique fairly, here is the concept as I understand it:

- **Entities → profiles.** Primary entity types are people (contacts) and companies (accounts); secondary types include deals and addresses. Each entity gets a profile.
- **Profile = materialized aggregate.** A profile aggregates information from many sources (Gmail, CRM, third-party data vendors, call recorders, calendars, notes) into one instantly-consumable document.
- **Raw log beneath the profile.** Under each profile is a log of raw data updates from those sources, giving provenance and traceability. Raw updates are immutable and cannot be edited by users.
- **Edits are versioned, not destructive.** Users can edit the profile, but each edit creates a *new* record update — explicitly analogous to **Slowly Changing Dimension (SCD) Type 2** in data warehousing. This yields auditability and recoverability.
- **A graph links profiles.** Asynchronous processes read profiles and build a graph that functions "like, but not exactly like" relational keys — linking contacts to companies, deals to companies, and minting new entity types such as "industry." This enables GraphRAG and graph analysis.
- **A Parquet tier powers analytics.** Other async processes load relevant fields into Parquet to answer revenue projection, ACV, LTV, ICP, and segmentation questions, plus predictive/prescriptive analytics (best time to reach out; campaign scheduling via mixed-integer programming).
- **The headline use case is agentic.** Entity.md organizes context from many sources, materializes the aggregate for instant retrieval, and surfaces pre-computed intelligence (graph, analytics) over data that can exceed an LLM's context window.

Claimed benefits: (1) system of record with provenance/lineage; (2) RAG; (3) GraphRAG; (4) recommendations; (5) analytics; (6) predictive analytics; (7) better accuracy via multi-source curation.

This is a coherent, ambitious vision. The critique that follows is not "this is wrong," it is "most of this is a known, named discipline, and the 20% that is novel is where the hard, unspecified work lives."

---

## 3. What Karpathy's "LLM Wiki" actually says — and how Entity.md relates

The gist (`karpathy/442a6bf555914893e9891c11519de94f`, "llm-wiki") describes a pattern, not an implementation. Its core claims:

- **RAG re-derives; a wiki compounds.** Instead of retrieving chunks from raw docs at query time, an LLM *incrementally builds and maintains* a persistent, interlinked Markdown wiki that sits between you and the raw sources. "The wiki is a persistent, compounding artifact."
- **Three layers.** *Raw sources* (immutable, the source of truth) → *the wiki* (LLM-owned Markdown pages) → *the schema* (a `CLAUDE.md` / `AGENTS.md` config telling the LLM how to maintain the wiki). Entity.md's "raw log / profile / conventions" maps onto this almost one-to-one.
- **Operations: ingest, query, lint.** Ingest reads a source and touches 10–15 wiki pages; query synthesizes answers that can be *filed back* into the wiki so explorations compound; **lint** periodically health-checks for contradictions, stale claims, orphan pages, and missing cross-references.
- **index.md + log.md.** A content catalog and an append-only chronological log. Karpathy explicitly notes the index-first approach "works surprisingly well at moderate scale (~100 sources, ~hundreds of pages) and avoids the need for embedding-based RAG infrastructure." **This scale caveat matters enormously for CRM** (see §7.3).
- **Lineage:** the wiki "is just a git repo of markdown files. You get version history, branching, and collaboration for free." The idea is framed as a modern **Memex** (Vannevar Bush, 1945).

The comment thread (hundreds of responses, April–June 2026) is itself a valuable dataset, because practitioners running this in production surfaced the exact failure modes Entity.md will hit:

- **Taxonomy drift is the #1 structural risk.** `@equationalapplications`: "an unconstrained LLM will generate company, Company, Business, and Organization across different runs, making it impossible to build reliable app UI dashboards." Their answer is a **Per-Entity Seeded Ontology** with three modes (Strict/seeded, Emergent, Off). This is directly relevant because Entity.md explicitly wants dashboards and analytics *and* wants to auto-mint entity types — the two are in tension.
- **Drift / stale cross-references is the #1 operational failure.** `@distorx` (running the pattern at ~4,000 interlinked concepts for ~6 months): "the agent under-updating cross-references on ingest, so pages silently go stale. The lint pass is *not* optional; we run it on a timer."
- **Flat index breaks past a few hundred pages.** Same commenter: past a few hundred pages they added "hybrid search (SQLite FTS5 + on-device embeddings, reciprocal-rank-fused) … ~1 ms keyword, ~350 ms hybrid," exposed as CLI + MCP.
- **Deterministic code for the boring parts, LLM for judgment.** Multiple practitioners (`@Mirorrn`, `@alfadur7`, `@maurizio-persi`) independently converged on: use Python for intake, validation, routing, and provenance; reserve the LLM for synthesis and judgment; never let the agent read page bodies just to find what is relevant — give it a "map" (shortest path, neighbors, BM25/vector) and let it pick ~10 pages to read.
- **Read-path beats write-path for cost.** `@alexesDev` (trip2g): focused section-level retrieval is ~15× cheaper than dumping a note and ~23× cheaper than grep-and-read; argues you may not even need a typed graph if the read path is disciplined.
- **A confidence / verification lifecycle per page** was independently requested and endorsed (`@william-Johnason`, `@devmubs`): each page carries a status so the system knows what to re-examine when new sources arrive.

The single most useful thing you can do is treat that comment section as a free requirements document. Nearly every hard lesson there is a requirement for Entity.md.

---

## 4. Prior-art landscape — the field is crowded

Entity.md sits at the intersection of four bodies of work. Being honest about each is what makes the project credible rather than "another slopcannon aimed at Karpathy's gist" (a real, cited complaint in the thread).

### 4.1 The Markdown knowledge-base lineage (your format is here already)

| Project | What it is | Relation to Entity.md |
|---|---|---|
| **Karpathy LLM Wiki** (Apr 2026) | The pattern: raw → wiki → schema, ingest/query/lint | Entity.md is a CRM-specialized instance |
| **Open Knowledge Format (OKF) v0.1** — Google Cloud (Jun 2026) | Vendor-neutral spec: directory of Markdown + YAML frontmatter; **file path = concept identity**; exactly one required field (`type`); untyped Markdown-link edges; optional `index.md` / `log.md` | The *format standard* to conform to. Explicitly a non-goal: fact-level provenance, versioning, entity resolution, typed edges, analytics — i.e., your whitespace |
| **brain.md / projectbrain.md** (MindMux) | Apache-2.0 "git-native standard"; each page has a rewritable `compiled_truth` **plus** an append-only `timeline`, written atomically so "understanding can never change without a trace"; 5 categories incl. `person` | The closest *provenance* precedent. Same idea, aimed at coding-agent decisions |
| **Basic Memory** (basicmachines-co) | Markdown is source of truth; SQLite is a derived index; typed relations `relation_type [[Target]]` and categorized observations `- [category] text` | The most mature per-entity Markdown + graph engine; no lineage / resolution / analytics |
| **expo-llm-wiki / core-okf** (equationalapplications) | TS + SQLite; immutable vs mutable facts (`source_type`); **Per-Entity Seeded Ontology** (Strict/Emergent/Off); `okf_type` column; `edges` table; imports/exports OKF | The closest *graph + provenance-lite* precedent; no cross-source resolution, no analytics, "no graph traversal API yet" |
| **llmbase** (Hosuke), **llm-wiki-newsroom** (alfadur7), **qmd** (tobi), **trip2g** | Web UI; multi-agent "newsroom" authoring/review; local BM25+vector+rerank search; Markdown-vault-over-MCP with federation | Reference implementations of retrieval, linting, multi-agent maintenance you can borrow rather than build |

### 4.2 The Markdown-CRM instances (your direct precedents)

- **Aakeeo — "Your CRM Is a Folder of Markdown Files"** (`github.com/Aakeeo/llm-wiki-crm`). One `.md` per entity; YAML frontmatter; `[[wikilinks]]`; `_inbox/` for raw ingest; `CLAUDE.md` brain; Dataview dashboards; git for history ("diff your pipeline over time"). Tested at ~50 contacts / ~30 companies / ~100 interactions. **This is the single closest artifact to Entity.md.** What it lacks is precisely your delta: an immutable log-as-source-of-truth (it mutates files in place), Parquet analytics, formal lineage, GraphRAG.
- **John Januszczak — "A Markdown-Native CRM for the Agent Era"** (`github.com/jjanuszczak/crm-llm`). A Markdown vault as system-of-record with *staged* ingestion and an explicit "observed facts vs. inferred judgments vs. staged vs. durable truth" distinction — already reaching for your provenance layer.
- The idea is in the water — via the Karpathy gist and a related Show HN ("a Karpathy-style LLM wiki your agents maintain," ~260 pts). *(Correction to an earlier draft: the "Ask HN: Is a purely Markdown-based CRM a terrible idea?" thread I once called "active" actually drew only 1 point and 1 comment — see [`markdown-crm-tradeoffs.md`](markdown-crm-tradeoffs.md).)*

### 4.3 The data infrastructure Entity.md re-implements

- **Master Data Management (MDM) / golden record / survivorship.** Producing one trusted record per entity from conflicting sources via explicit, per-attribute **survivorship rules** (authoritative source, recency, quality threshold, conflict resolution) is the definition of MDM. Your "materialized aggregation" *is* a golden record; "the human/LLM edits the Markdown" is exactly the ad-hoc, non-reproducible merge MDM exists to replace.
- **Identity / entity resolution (ER).** Deciding *which records are the same entity* is the actual hard problem — deterministic keys where possible, else probabilistic **Fellegi–Sunter** scoring (Splink, Zingg, Dedupe). "One file per entity" *assumes ER is already done*; it begs the question.
- **SCD Type 2 → bitemporal.** Serious systems of record are **bitemporal**: they separate *valid time* (when a fact was true in the world) from *transaction time* (when you recorded it), enabling retroactive correction and "what did we believe on date X." A user edit and a vendor backdating a fact are different time semantics; a single git timestamp collapses them.
- **Event sourcing / CQRS / Kappa.** "Immutable log is the truth; the profile is a projection" is textbook event sourcing + CQRS; "the log is the single source of truth" is Kappa architecture (Kleppmann's "turning the database inside-out"; Helland's "Immutability Changes Everything"). This is the *strongest-founded* part of your design — embrace the vocabulary and its guarantees.
- **Ingestion = Change Data Capture (CDC).** Pulling changes from Gmail/CRM/vendors is CDC — famously tricky (dual writes, ordering, idempotency, dedupe). "Async scripts" understates it.
- **Provenance = W3C PROV.** There is a standard (PROV-DM/PROV-O) modeling *entities, activities, agents* and derivation for exactly your auditability claim. Bespoke YAML provenance reinvents it.
- **Analytics = medallion / lakehouse.** "Raw log → curated profile → Parquet" is bronze → silver → gold. Fine in aspiration; the mechanism (one Parquet file per entity) triggers the **small-files problem** that destroys columnar scan performance. The gold layer needs a governed table format (**Iceberg / Delta / DuckDB**) with compaction, not per-entity files.
- **GraphRAG.** Your graph plan mirrors Microsoft GraphRAG: entity-centric graph, **Leiden** community detection, hierarchical community summaries for global questions, hybrid vector + graph retrieval. Right architecture — but auto-minting entity types collides with **ontology drift**.
- **Agentic memory / temporal KGs.** **MemGPT/Letta** (tiered self-editing memory), **Mem0**, and especially **Zep / Graphiti** — a **bitemporal knowledge graph** for agent memory where facts are *invalidated, not deleted*, each edge carries event-time + ingestion-time, and episodes give provenance — already solve the "facts that change over time, with provenance" problem you are reaching for, and beat MemGPT on retrieval benchmarks. **Cognee** does the KG+vector build on Postgres. Entity.md's differentiator versus these is *human-legibility and git-nativeness*, not the temporal model — so borrow their temporal model.

### 4.4 The incumbents (why the moat is narrow)

Each major CRM/CDP has *one* of your three pillars, none has all three in a portable, readable artifact:

- **HubSpot** (Smart CRM / Breeze) has the best real per-field provenance — property history with value + timestamp + change-source from ~45 sources, API-queryable — but it is a capped, mutable revision log, not a document.
- **Attio** has genuine valid-time versioning (`active_from`/`active_until`) but only coarse actor types, and enriched attributes are exempt from history.
- **Clay** has per-provider "waterfall" attribution but overwrites and does not version cell values.
- **Day.ai** auto-builds narrative context and cites sources — the sharpest threat — but stores HTML, cites at query time, no versioning. Its public Materialize case study validates your exact thesis (split a full-fidelity write path from a flattened read path with `value_history`).
- **Salesforce Data Cloud**'s unified profile "retains no data from the source profile, so you can't trace data lineage" on the golden record; the only true immutable value-history is the paid Shield Field Audit Trail — and it is not a document.
- **RudderStack Profiles** defines entities + ID-stitching in *version-controlled YAML* compiled to a warehouse identity graph — the uncomfortably-close "composable CDP" version of your backend.

The sharpest objection to the whole project: *incumbents partly do this already, and the reason they do not ship a portable, git-committable, vendor-neutral Markdown profile is that it is against their lock-in interest — which is a real wedge, but an integration/positioning moat, not a technology moat.* Day.ai or Attio could ship "emit a Markdown projection with provenance" in a quarter. Your defensibility rests on being **cross-source and vendor-neutral** (the thing incumbents structurally won't build) plus provenance rigor the indie Markdown-CRM projects won't build.

---

## 5. What the design gets right

Give credit precisely:

1. **Log-as-source-of-truth with a materialized projection** is the correct backbone (event sourcing / CQRS / Kappa). Keeping raw updates immutable and treating the profile as a derived view is exactly right and is the part most indie Markdown-CRMs get *wrong* (they mutate files in place).
2. **A human- and LLM-legible materialized entity document as the editing/reading surface** over a provenance log is a genuine UX and trust advance over opaque graph memory (Graphiti/Zep) or warehouse tables (CDPs). This is your real novelty; protect it.
3. **Separating "instantly consumable aggregate" from "big-data intelligence" (graph + analytics)** correctly acknowledges that the useful answers often exceed a context window and should be pre-computed.
4. **Provenance as a first-class, user-visible feature** is the right thing to sell to RevOps in an agentic world ("which source said this title, and when? what did it used to be?" is a question no CRM answers today).
5. **Multi-source curation for accuracy** is well-founded (it is what MDM and enrichment waterfalls exist to do).

---

## 6. Design shortcomings (ranked by severity)

### S1 — Entity resolution is assumed away (critical)
"One Markdown file per entity" presupposes you already know that `jane@acme.com`, "Jane D." from Salesforce, and "J. Doe" from an enrichment vendor are the same person, and that "Acme", "Acme Inc.", and `acme.com` are one account. **That determination is the core CRM problem**, and nothing about Markdown-in-git helps. Without a real resolution layer you get either duplicate profiles (silent data fragmentation) or wrong merges (silent data corruption) — both fatal to the analytics and agent use cases. *Fix:* a dedicated resolution stage (deterministic keys → probabilistic Fellegi–Sunter clustering via Splink/Zingg) with **reversible merge/split**, keyed on stable IDs, not file paths.

### S2 — The provenance model is under-specified where it matters (critical)
The SCD-2 analogy captures *one* time axis. A trustworthy system of record is **bitemporal** (valid time vs transaction time) so you can record retroactive corrections and answer "what did we believe on date X." "User edit creates a new record" also silently mixes three different assertion types — an *observed* source fact, an *inferred* LLM judgment, and a *human* correction — that need different trust and different survivorship treatment. A single git commit timestamp cannot express any of this. *Fix:* a structured, append-only, **bitemporal** provenance ledger per attribute (source, assertion type, valid-from/valid-to, transaction time, confidence, supersedes) expressed in W3C PROV-compatible terms — borrow Graphiti's edge-invalidation model and brain.md's atomic "rewrite truth + append timeline" invariant. *(Nuance: storing two timestamps is trivial — the hardness is valid-time often being unknown, interval/overlap bookkeeping on corrections, two-axis as-of queries and temporal joins, and the fact that survivorship and analytics then become time-parameterized. See [`faq-concepts.md`](faq-concepts.md).)*

### S3 — Golden-record survivorship is prose, not rules (high)
"The LLM/human edits the profile" is a non-reproducible merge. If the profile is a *projection* of the log (as claimed), then the merge from N conflicting source values to one displayed value must be a **declarative, per-attribute survivorship policy** (e.g., "title: prefer the human override, else the most recent LinkedIn value, else highest-confidence vendor") — otherwise the profile is not reproducible from the log and the whole provenance claim is undermined. *Fix:* survivorship rules as config, applied deterministically; the LLM proposes edits, but they land as a rule or an override in the log, not as free-text mutation.

### S4 — Analytics on per-entity files is the small-files problem (high)
Materializing one Parquet (or Markdown) file per entity is the canonical way to *destroy* columnar performance: metadata and open-file overhead dominate, scans crawl. Plain Parquet also lacks ACID, schema evolution, and time-travel. *Fix:* the gold layer is a single compacted, columnar, governed table (DuckDB over a partitioned Parquet dataset, or Iceberg/Delta), rebuilt from the log/profiles — not per-entity files. Per-entity files remain the *serving/serving-to-agent* representation, not the *analytics* representation. *(Nuance: "LLM-extract-to-Parquet then query" is genuinely easy for a bounded schema; the hard parts are schema governance/drift, extraction reliability/cost/non-reproducibility, doing entity resolution first so aggregates don't double-count, and keeping the projection in sync via CDC. See [`faq-concepts.md`](faq-concepts.md).)*

### S5 — Auto-minting entity types guarantees taxonomy drift (high)
Letting async processes "create new entity types like industry" with an unconstrained LLM produces `industry` / `Industry` / `sector` / `vertical` synonyms across runs — the exact drift `@equationalapplications` documented — which makes reliable dashboards impossible and fragments the graph. *Fix:* a **governed, versioned ontology** with a seed vocabulary (Strict mode for entity/edge types that back dashboards) and a controlled "emergent" path (new types are proposed, normalized/canonicalized, and reviewed before promotion), not free minting.

### S6 — Two writable surfaces create a consistency problem (high)
If both the profile (LLM/human edits) *and* the graph/analytics (async jobs) are derived, but the profile is *also* directly editable, you have two sources of truth that will diverge. Which wins when the log says one thing and a human edited the Markdown to say another? *Fix:* make the profile a **pure projection** — human edits are just another (high-priority) event in the log, never a direct file mutation. The rendered `.md` is always regenerable; if you can't delete and rebuild every profile from the log, you don't actually have a system of record.

### S7 — Retrieval: the flat index breaks at CRM scale (high)
Karpathy's index-first approach is explicitly a "~hundreds of pages" technique. A mid-market CRM is 10k–1M+ contacts. At that scale, "read index.md then drill in" collapses and naive "grep the vault" is both slow and token-expensive. *Fix:* a hybrid retrieval tier from day one (BM25/FTS + embeddings + rerank, RRF-fused; e.g., qmd or SQLite FTS5 + on-device vectors), exposed as CLI + MCP, with the index reduced to a routing file plus per-segment sub-catalogs.

### S8 — Security, PII, and right-to-erasure vs. immutability (high, often fatal in enterprise)
An immutable log of personal data collides head-on with **GDPR/CCPA erasure and rectification rights**. Git is all-or-nothing on file access with no row/field-level ACLs, no encryption-at-rest story, and no redaction primitive. A folder of plaintext customer PII synced to laptops is a compliance and breach-surface problem the moment you leave single-user local use. *Fix:* design erasure as **crypto-shredding** (per-subject keys; delete the key to tombstone the data while preserving the log's structural integrity), field-level classification/redaction in the projection, and an access model that git does not provide.

### S9 — Token cost / context reloading (medium)
Practitioners report the dominant token burn is *repeated context loading* (re-reading `CLAUDE.md`, `index.md`, manifests) across sessions, not reasoning. A naive "agent reads the whole profile + neighbors" pattern will be expensive at scale. *Fix:* progressive disclosure (search → expand one level → read only the needed section), deterministic routing files, and subagents for narrowing so the orchestrator's context stays clean.

### S10 — Concurrency / multi-writer merges (medium)
Many async writers + human edits into text files produce semantic conflicts that git resolves *textually* (or not at all). Structured data needs structured merge. *Fix:* serialize writes through the append-only log (single-writer-per-entity or event ordering), not through concurrent file edits.

### S11 — Naming (medium, but do it now)
Covered in §9. Short version: rename.

---

## 7. Recommended architecture

The good news: fixing S1–S8 does **not** require abandoning the vision. It requires putting a correct, mostly-boring data spine under the legible-Markdown surface, and conforming to the format standard instead of inventing one.

### 7.1 Conform to OKF; differentiate above it
Make every Entity.md entity file a **valid OKF Concept** (directory of Markdown, path-as-identity, one required `type`, tolerant consumers). OKF's non-goals (provenance-as-data, versioning, resolution, typed edges, analytics) are precisely your feature set, and OKF ignores extra frontmatter by spec, so you can extend it losslessly. This buys interop with the OKF ecosystem and Karpathy-thread credibility for near-zero cost, and it reframes the project honestly: *not a new format, an opinionated CRM layer on the emerging one.*

### 7.2 The corrected layer model

```
        SOURCES                Gmail · CRM · vendors · calendars · call recorders · notes
           │  (CDC: idempotent, ordered, deduped)
           ▼
  L0  RAW EVENT LOG        append-only, immutable, BITEMPORAL
                           (source, assertion_type, valid_time, tx_time, confidence, payload)
           │
           ▼
  L1  IDENTITY RESOLUTION  deterministic keys + probabilistic clustering (Fellegi–Sunter),
                           reversible merge/split → stable entity IDs
           │
           ▼
  L2  MATERIALIZED PROFILE  golden record via DECLARATIVE per-attribute survivorship
       (the .md)            → rendered as an OKF-conformant Markdown file (the trust surface)
           │
     ┌─────┴───────────────┐
     ▼                     ▼
  L3 TYPED GRAPH        L4 COLUMNAR GOLD
   governed ontology      compacted DuckDB/Iceberg table (NOT per-entity files)
   (seeded + reviewed),   → analytics, segmentation, ICP/LTV/ACV
   Leiden communities     → predictive (best-time-to-reach) / prescriptive (MIP scheduling)
   → GraphRAG
```

Key inversions from the original design:
- The profile `.md` is a **pure projection**, never a writable source of truth. Delete-and-rebuild-from-log must always work. (Fixes S2, S3, S6.)
- **Resolution is an explicit stage**, not an assumption. (Fixes S1.)
- **Analytics reads a compacted table**, not per-entity files. Per-entity `.md` is the agent/human serving layer only. (Fixes S4.)
- **The ontology is governed and versioned.** (Fixes S5.)
- **Retrieval is hybrid from day one.** (Fixes S7.)

### 7.3 Deterministic core, LLM for judgment
The strongest, most repeated lesson from practitioners: do the boring, high-volume work (CDC intake, validation, resolution blocking, survivorship application, graph/edge extraction from structured fields, Parquet projection, lint) in **deterministic code**, and reserve the LLM for what only it can do (reading unstructured email/calls, proposing edits, disambiguating hard resolution cases, writing narrative profile prose, suggesting new questions/sources). This is cheaper, more reproducible, and more auditable — and it maps perfectly onto your immutable-raw vs. curated-profile split.

### 7.4 Retrieval and analytics, concretely
- **Retrieval:** SQLite FTS5 + on-device embeddings, reciprocal-rank-fused, exposed as a CLI and an MCP server (borrow qmd or the pattern). Index-first for small tenants, hybrid for large. Progressive disclosure to control tokens.
- **Analytics:** DuckDB reading a partitioned, compacted Parquet dataset projected from L0/L2 (embedded, serverless, no infra). Graduate to Iceberg/Delta only when you need multi-writer ACID and time-travel at warehouse scale.

---

## 8. Pros and cons of the key design choices

**Markdown-as-source-of-truth vs. DB-as-source-of-truth with a Markdown projection.**
*Markdown-as-SoT* (Aakeeo, Basic Memory) is maximally legible, git-diffable, zero-infra, and portable — but it does not scale (small-files, no indexes, no ACLs), makes resolution/analytics awkward, and mixes derived and authored state. *DB/log-as-SoT with a Markdown projection* (recommended) keeps the legible surface while getting indexes, transactions, resolution, and compaction — at the cost of more moving parts and the discipline that the `.md` is regenerable, never hand-edited in place. For CRM at any real scale, the second wins; the first is right only for a single user with <1k entities.

**Git as the versioning engine vs. a purpose-built event log.**
*Git* gives you free history, branching, and a familiar audit trail (`@distorx`: "git history doubles as `log.md`"). But git has *one* timestamp (no bitemporality), textual (not semantic) merge, no field-level access control, and no query surface. *A purpose-built append-only log* gives bitemporality, structured queries, and ordering guarantees but you build and operate it. Recommendation: **log is authoritative; git optionally mirrors the projection** for human diffing — do not rely on git as the system of record.

**Seeded ontology vs. emergent ontology.**
*Emergent* (free LLM minting) is flexible and low-setup but drifts into synonym soup and breaks dashboards. *Seeded/strict* guarantees stable types for analytics but needs curation and can miss real new concepts. Recommendation: **hybrid** — strict for the entity/edge types that back dashboards and the graph; a governed "propose → normalize → review → promote" path for genuinely new types (this is exactly the `equationalapplications` three-mode design).

**Flat index vs. hybrid search.**
*Flat index.md* is delightfully simple and needs no infra — and is correct up to a few hundred pages. *Hybrid search* is mandatory beyond that. Recommendation: ship both; auto-switch on tenant size.

**Per-entity files vs. columnar table for analytics.**
*Per-entity files* are great for serving one entity to a human or agent; *catastrophic* for aggregate scans. *Columnar table* is the opposite. Recommendation: use each for what it is good at — do not compute ACV/LTV by scanning 200k Markdown files.

**Local-first / offline vs. hosted.**
*Local-first* (the whole Karpathy-thread ethos) is private, cheap, and portable, and several commenters built exactly that — but "almost everyone who would benefit most stops at the terminal" (`@despindola`). Your target users (sales/marketing/RevOps) are non-technical; the latent demand is in a **hosted, no-terminal on-ramp**. Recommendation: spec + reference impl are local-first and open; the eventual product is hosted.

---

## 9. The seven claimed benefits, assessed

1. **System of record with provenance/lineage** — *Achievable and your strongest pillar*, but only with a bitemporal ledger + declarative survivorship + an erasure story. As currently specced (SCD-2 + git), it is provenance *theater*: it looks auditable but cannot answer retroactive-correction or "what did we believe when" questions, and violates erasure law. Fix S2/S3/S8 and this becomes real and differentiating.
2. **RAG** — *Yes, and better than chunk-RAG* (the compounding-wiki thesis is sound). Needs the hybrid retrieval tier (S7) to hold at CRM scale.
3. **GraphRAG** — *Yes, architecturally correct* (entity graph + Leiden + community summaries). Blocked by ontology governance (S5) and by the fact that you first need resolved entities (S1) for the graph to mean anything.
4. **Recommendations** — *Plausible* once the graph and analytics tiers exist; this is a consumer of L3/L4, not a primitive. Don't over-promise before the spine exists.
5. **Analytics** — *Yes, but only on the columnar tier* (S4). ACV/LTV/segmentation are trivial in DuckDB/Iceberg and near-impossible over per-entity files.
6. **Predictive/prescriptive** (best-time-to-reach, MIP campaign scheduling) — *Real but downstream and easy to over-claim.* These are standard once L4 exists; MIP scheduling in particular needs clean, resolved, historical data — which is exactly what S1/S2 provide. Sequence it late.
7. **Better accuracy via multi-source curation** — *Yes, this is MDM's core benefit*, but "better" is a function of your **survivorship rules and resolution quality**, not of the Markdown format. The accuracy claim lives or dies on S1/S3, not on files.

Pattern: every benefit is real, and every benefit depends on the data spine (S1–S4) that the current design under-specifies. The Markdown surface is necessary for trust/UX but is not where any of the seven benefits actually come from.

---

## 10. Naming and positioning

**Naming — renamed from Profile.md → Entity.md.** The original name *Profile.md* was descriptive, not distinctive, and it collided:
- **Healthcare brands.** `profilemd.health` ("For Physicians") and `profilemd.com` (a Maryland cosmetic-surgery / med-spa) are live; `profilemed.com` too. "MD" read as *Medical Doctor*, biasing the name into healthcare and creating trademark risk in that class.
- **Domains gone.** The literal `profile.md` domain is registered (Moldova `.md`, resale-restricted).
- **Convention crowding.** A small, non-owning entrant in a fast-filling `X.md` convention (`AGENTS.md`, `SKILL.md`, `CLAUDE.md`, OKF's per-concept `.md`).

The project was renamed to **Entity.md** — a `*.md` *convention* name (you're naming a format, not trademarking a word), which is lower-risk and on-brand for an open standard. Caveat: "Entity" is a common software term, so Entity.md is fine as a spec/convention but is not itself a defensible trademark; if this becomes a product, clear a distinct coined brand (formal USPTO + domain + npm/PyPI + GitHub-org search). Full analysis and the ranked alternatives are in [`naming.md`](naming.md).

**Positioning — lead with provenance/trust, not "Markdown CRM."** For a sales/marketing/RevOps audience, "Markdown" and "git-native" mean nothing (and Aakeeo already owns "your CRM is a folder of Markdown files"). Lead with the pain that is about to become acute: **AI agents acting on stale, conflicting, unexplainable customer data.** The one-liner that fits both an open standard and the audience:

> *The trustworthy context layer for AI sales agents — every fact traced to its source, every change auditable.*

Markdown/git is the invisible implementation detail; provenance and vendor-neutral portability are the pitch. Given your chosen positioning (open standard + reference implementation), frame it like OKF/llms.txt: a small, permissively-licensed spec plus a working reference impl, explicitly OKF-conformant, whose differentiator is the CRM-grade provenance/resolution/analytics layer no one else has assembled.

---

## 11. Recommendations & phased roadmap

**Adopt now:** OKF conformance; log-as-source-of-truth with a *pure* Markdown projection; deterministic-core / LLM-for-judgment split; a mandatory scheduled lint; a hybrid retrieval tier; a governed seed ontology.

**Phase 0 — Spec + reference (this repo).** Publish the spec (OKF superset), the frontmatter/record/edge schemas, a seed CRM ontology, worked examples, and a minimal but *runnable* reference implementation: append to an immutable log → resolve (deterministic first) → materialize a profile via declarative survivorship → lint → export a DuckDB/Parquet analytics table. This proves the spine, not just the format.

**Phase 1 — Resolution + provenance depth.** Probabilistic ER (Splink) with reversible merge/split; the bitemporal ledger; PROV mapping; the erasure/crypto-shred design.

**Phase 2 — Graph + analytics.** Typed edges under the governed ontology; Leiden communities; GraphRAG retrieval; the columnar gold table with ICP/LTV/ACV/segmentation.

**Phase 3 — Predictive/prescriptive + hosted on-ramp.** Best-time-to-reach models; MIP campaign scheduling; a no-terminal hosted product for the non-technical majority.

**Things to *not* do:** do not invent a Markdown format; do not treat git as the system of record; do not auto-mint types freely; do not compute analytics over per-entity files; do not ship a plaintext-PII folder as an enterprise story; do not lead marketing with "Markdown."

---

## 12. Bottom line

The idea makes sense, and the direction of travel (legible, provenance-backed, agent-first customer data) is where the market is going — Day.ai and Salesforce Data 360 are already moving there behind their walls. But Entity.md as described is ~80% a re-implementation of named, mature disciplines (event sourcing, MDM, ER, bitemporal SoR, medallion, GraphRAG, temporal-KG memory) and a published pattern (LLM Wiki / OKF), with the genuinely novel 20% — a human/LLM-legible materialized entity document over a real provenance spine — resting on three problems the current design assumes away (resolution, bitemporal provenance, analytics-at-scale). Fix those three, conform to OKF, rename, and lead with trust, and you have a small, honest, defensible open standard plus a reference implementation that a RevOps team — and their agents — would actually adopt.

---

## Addendum — 2026-07 update (landscape detail, integration, traction, concept nuance)

Deeper research since v1.0 refined several points; details live in linked docs.

- **Detailed project profiles** — Aakeeo, Januszczak, OKF, brain.md (data models, pros/cons, use cases): [`landscape-deep-dive.md`](landscape-deep-dive.md).
- **Traction reality check.** The "markdown CRM" niche has ~zero adoption (Aakeeo ≈ 0 stars; Januszczak ≈ 2). Real adoption/funding sits in agent-memory infra — Graphiti (~26k), Cognee (~17k, $7.5M seed, *named production users*: Bayer, Knowunity, U. Wyoming), Basic Memory (~3k, paid cloud) — plus the Karpathy gist (~41k) and OKF (~6k in ~2 months, Google-backed). Implication: demand for "markdown CRM" *as a category* is unproven — lead with trustworthy, integrated, agent-legible customer data, not "markdown."
- **Data-integration thesis (validated, with a caveat).** Landing many sources in a raw lake + offline processing is correct and under-served by the wiki cohort (only Januszczak does real multi-source ingestion, single-user). But integration itself is *table stakes* borrowed from CDPs / Salesforce Data Cloud; your edge is the provenance-first, agent-legible *output*, not integration per se. See [`data-integration.md`](data-integration.md) — now including a concrete connector + staging (stage → review → commit) design.
- **Use cases (retrieval, lookalikes, next-best-action + more).** A cited, critical assessment: retrieval is a clear win for entity-centric/multi-hop/grounding (neutral for point lookups/freshness); lookalikes work but are bounded by label/seed discipline (bitemporality is both the leakage cure and temptation); NBA needs an added treatment/exposure log + deliberate exploration or it collapses into observational curve-fitting. Strongest downstream value: golden-record/dedup, GDPR/audit, bitemporal graph Q&A, CRM hygiene. See [`use-cases.md`](use-cases.md).
- **Concept nuance (conceding what's easy).** Storing bitemporal timestamps and LLM-extracting a bounded schema into Parquet are both genuinely easy; the hardness is the semantics/governance layer above them. See [`faq-concepts.md`](faq-concepts.md).
- **Markdown-CRM good-idea-or-not** verdict (with the corrected HN reading): [`markdown-crm-tradeoffs.md`](markdown-crm-tradeoffs.md).
- **Naming** — renamed *Profile.md* → **Entity.md** (chosen from 10 ranked candidates; "Entity" is generic so it's a convention name, not a trademark): [`naming.md`](naming.md).

## Sources

**Primary pattern & standard**
- Karpathy, "LLM Wiki" gist — https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
- Open Knowledge Format (OKF) v0.1, SPEC — https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md
- Google Cloud, "How the Open Knowledge Format can improve data sharing" — https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing/

**Closest prior art**
- Aakeeo, "Your CRM Is a Folder of Markdown Files" — https://www.aakeeo.com/blog/llm-wiki-crm
- John Januszczak, "A Markdown-Native CRM for the Agent Era" — https://januszczak.org/lab/crm-llm/
- brain.md / projectbrain.md (MindMux) — https://github.com/mindmuxai/brain.md · https://projectbrain.md/
- Basic Memory — https://github.com/basicmachines-co/basic-memory
- expo-llm-wiki / Per-Entity Seeded Ontology (equationalapplications) — https://github.com/equationalapplications/expo-llm-wiki
- llmbase (Hosuke) — https://github.com/Hosuke/llmbase
- qmd (local hybrid markdown search) — https://github.com/tobi/qmd
- "Ask HN: Is a purely Markdown-based CRM a terrible idea?" — https://news.ycombinator.com/item?id=47721153

**Data-engineering foundations**
- Kleppmann, "Turning the Database Inside-Out" — https://martin.kleppmann.com/2015/03/04/turning-the-database-inside-out.html
- Kleppmann, "Change Data Capture: a surprisingly tricky problem" — https://martin.kleppmann.com/2015/11/13/change-data-capture-at-all-your-base.html
- Azure Architecture Center, "Event Sourcing pattern" — https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing
- Splink (probabilistic record linkage / Fellegi–Sunter) — https://moj-analytical-services.github.io/splink/
- W3C PROV Overview — https://www.w3.org/TR/prov-overview/
- Bi-temporal SCD Type 2 (valid vs transaction time) — https://softwarepatternslexicon.com/bitemporal-modeling/bi-temporal-data-warehouses/bi-temporal-slowly-changing-dimensions-scd-type-2/
- Medallion architecture — https://www.ml4devs.com/what-is/medallion-architecture/
- Microsoft GraphRAG (community detection / Leiden) — https://www.mintlify.com/microsoft/graphrag/concepts/community-detection
- "Ontology drift" — https://arxiv.org/abs/2108.05401

**Agentic / temporal-KG memory**
- Zep: A Temporal Knowledge Graph Architecture for Agent Memory (arXiv 2501.13956) — https://arxiv.org/abs/2501.13956
- Graphiti (getzep) — https://github.com/getzep/graphiti
- Cognee — https://github.com/topoteretes/cognee
- MemGPT / Letta (arXiv 2310.08560) — https://arxiv.org/abs/2310.08560

**Incumbents / market**
- HubSpot property change sources — https://knowledge.hubspot.com/properties/hubspots-change-sources
- Attio actors / valid-time — https://docs.attio.com/docs/actors
- Salesforce Data Cloud unified profiles (lineage caveat) — https://trailhead.salesforce.com/content/learn/modules/data-and-identity-in-salesforce-cdp/get-to-know-unified-profiles
- RudderStack Profiles — https://www.rudderstack.com/docs/profiles/overview/
- Day.ai × Materialize case study — https://materialize.com/customer-stories/day-ai/
- People Data Labs Person Changelog API — https://docs.peopledatalabs.com/docs/person-changelog-api

*Naming collisions that forced the rename of the original "Profile.md": profilemd.com, profilemd.health, profilemed.com (all live healthcare brands). Renamed to Entity.md.*
