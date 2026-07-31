# Landscape deep-dive: the four projects, compared

Detailed profiles of the four projects you asked about — **Aakeeo's LLM Wiki CRM**,
**Januszczak's crm-llm**, **Google's OKF**, and **brain.md** — plus how they compare,
their traction, and (critically for your idea) whether any of them treats **multi-source
data integration** as central. All four descend from Karpathy's April 2026 "LLM Wiki"
gist. Two are CRMs, one is a format spec, one is coding-agent memory.

---

## Shared DNA (all four)

Markdown files + YAML frontmatter as the durable store; local-first and git-versioned;
human-readable *and* agent-parseable; `[[wikilink]]`/markdown-link edges; a reserved
catalog/history file pattern (`index.md` / `log.md`); the LLM does the bookkeeping while
the human supplies judgment; and an explicit "no vector database" stance. They diverge
on domain, artifact type, edge semantics, provenance rigor, and — most sharply — on data
integration.

---

## 1. Aakeeo — "Your CRM Is a Folder of Markdown Files" (`llm-wiki-crm`)

**What it is.** An open-source personal/small-team CRM that is literally a folder of
markdown files maintained by an LLM. You drop raw notes (meeting notes, pasted email,
call transcripts) into an inbox; the LLM extracts contacts, companies, deals,
interactions, and tasks and writes cross-linked pages you browse in Obsidian.
([blog](https://www.aakeeo.com/blog/llm-wiki-crm) · [repo](https://github.com/Aakeeo/llm-wiki-crm))

- **Origin:** Aakeeo Technologies (Bengaluru; a SuiteCRM consultancy), ~April 2026. **MIT.** No code — a data/template repo (markdown + YAML + Dataview queries).
- **Data model:** `CLAUDE.md`/`AGENTS.md` (the "brain"), `_templates/`, `_inbox/` (drop zone), `_dashboards/` (Dataview), `contacts/ companies/ deals/ interactions/ tasks/`, `wiki/` (index + activity log), `raw/`. One markdown file per entity with YAML frontmatter (queried by the **Dataview** plugin — that's the only "database") and untyped `[[wikilinks]]`. Git = history.
- **How it works:** human drops a file and says "process this"; one note explodes into 5–10 linked pages. Query = NL question → LLM reads pages → cited answer. Update = "move the Acme deal to negotiation." Lint = health check for stale deals/broken links.
- **Best for:** a solo consultant/founder managing ~20–50 relationships who refuses to do CRM data entry. Explicit "capture layer" framing: get clean current data, migrate to a real CRM later via CSV.
- **Stated limits:** non-deterministic (compliance non-starter); no multi-user, permissions, audit trails, or conflict resolution; context-window ceiling; "not a replacement for a real CRM at 50+ users."

**This is the single closest artifact to your idea** conceptually — but it *mutates files
in place* (no immutable log), has no analytics, no formal lineage, and (below) no data
integration.

## 2. Januszczak — "A Markdown-Native CRM for the Agent Era" (`crm-llm`)

**What it is.** A far more elaborate **agentic personal CRM** that turns Google Workspace
activity into structured relationship memory. Specialized LLM "skills" ingest Gmail/
Calendar (plus Drive, Granola, WhatsApp), *stage* proposed updates as JSON, and a human
reviews before anything commits. Built for relationship-led advisory/dealmaking.
([post](https://januszczak.org/lab/crm-llm/) · [repo](https://github.com/jjanuszczak/crm-llm))

- **Origin:** John Januszczak (fintech operator/advisor), ~March–June 2026. **No license declared** (source-available). **Python.**
- **Data model:** two layers — `crm-llm/` (logic) and a private `crm-data/` vault (system of record). A rich schema (~17 record types: Organization, Account, Contact, Lead, Opportunity, Engagement, Deal, Retainer, Invoice, Payment, Note, Activity, Task, Source Artifact, Inbox…), with semantic distinctions enforced as **business logic**. Typed wiki-links in frontmatter (`account: "[[Example Account]]"`); generated `DASHBOARD.md`/`INTELLIGENCE.md`/`RELATIONSHIP_MEMORY.md`; `index.md` + append-only `log.md`; JSON **staging** files + sync checkpoints; a read-only FastAPI over the vault.
- **How it works:** daily loop ingests Workspace → LLM **stages** proposals into `staging/*.json` → **human reviews** → reconciles → refreshes dashboards. Stated philosophy: "Gmail and Calendar ingestion do not directly rewrite the CRM blindly. They stage… the human remains in the loop where judgment is required." An explicit observed / inferred / staged / durable-truth discipline.
- **Best for:** a single technical power-operator in advisory/investing who wants an auto-updating relationship memory fed from real Google Workspace + call/chat streams.
- **Stated limits:** single-user; "rough edges"; depends on local CLIs; ~2 GitHub stars, no license — a personal system, not a product.

**This is the one project that treats integration as central** (see cross-cut below), and
its **staging → human-review → commit** pattern is the closest anyone comes to your
"immutable raw record + curated projection" instinct.

## 3. Google — Open Knowledge Format (OKF)

**What it is.** Not a CRM and not an app — an **open specification (v0.1, draft)** that
formalizes the LLM-wiki pattern into a portable, vendor-neutral *format* so wikis written
by different producers can be consumed by different agents without translation.
([SPEC](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md) · [blog](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing/))

- **Origin:** Google Cloud (Data Cloud/BigQuery team; Sam McVeety, Amir Hormati), announced **June 12, 2026**. Repo `GoogleCloudPlatform/knowledge-catalog`, Apache-2.0.
- **Data model:** a **Knowledge Bundle** = directory tree of markdown. A **Concept** = one file; **Concept ID = path minus `.md`**. Reserved `index.md` (progressive-disclosure listing) and `log.md` (history). Frontmatter has exactly **one required field: `type`** (a free string, not registered); recommended `title`, `description`, `resource`, `tags`, `timestamp`. **Edges are plain markdown links** and are *untyped* — the relationship kind lives in prose. Body conventions: `# Schema`, `# Examples`, `# Citations`. No schema registry, no DB, no required tooling; consumers MUST tolerate unknown types and broken links.
- **How it works:** deliberately separates **producers** from **consumers**. Google ships a BigQuery→OKF enrichment agent, a static HTML graph visualizer, and sample bundles.
- **Best for:** data teams and agent builders who want "metadata as code" — a lingua franca for schemas, metrics, runbooks.
- **Non-goals (explicit):** no fixed taxonomy; no storage/serving/query infra; doesn't replace domain schemas (Avro/Protobuf/OpenAPI) — only references them. No provenance-as-data, no versioning of facts, no entity resolution, no analytics.

**This is the format standard to conform to** — its non-goals are precisely your feature
set (see [`okf-interop.md`](okf-interop.md)).

## 4. brain.md / projectbrain.md (MindMux)

**What it is.** An agent-agnostic standard + toolkit for **persistent project memory** — a
`brain/` folder of markdown that stores a coding project's *decision-grade* knowledge (why
decisions were made, constraints, paths not taken), read/written only through one
zero-dependency CLI so any agent resumes context across sessions.
([site](https://projectbrain.md/) · [repo](https://github.com/mindmuxai/brain.md))

- **Origin:** MindMux, ~June 18, 2026, **Apache-2.0**, v0.1.0, **Node** (single zero-dep CLI). Inspired by Karpathy's LLM Wiki and GBrain.
- **Data model:** `BRAIN.md` (protocol entry point) + `brain/`: six fixed root pages (`background architecture flow mindmap stack roadmap`), a generated `index.md`, and `pages/*.md` in five categories (`decision concept project person reference`). Each page has frontmatter + **two sections: `compiled_truth`** (current authoritative answer, freely rewritten) and **`timeline`** (append-only evidence chain: decision/evidence/reversal/note). Edges are `[[page-id]]` links. No DB, no MCP, no runtime — "correct by construction" because every write goes through the CLI, which **atomically rewrites `compiled_truth` and appends a `timeline` entry in one write** ("you can't change understanding without a trace").
- **Best for:** developers whose coding agents lose context between chats — *coding-project* memory, not customer data.
- **Stated limits:** deliberately narrow scope; Claude Code/Codex only; v0.1.0.

**This is the closest provenance precedent** — its `compiled_truth` + `timeline` split is
almost exactly your "profile (projection) + immutable log," and worth borrowing directly.

---

## The crux for you: does any of them do multi-source data integration?

You're right that a CRM's core value (à la Salesforce) is integrating disparate tools and
a third-party ecosystem — and that this argues for storing raw records in a data-lake-like
substrate with offline processing. Here's the honest read on whether the others emphasize
this:

| Project | Multi-source integration? | How |
|---|---|---|
| **Aakeeo** | **No** — manual drop only | Human pastes files into `_inbox/`. FAQ boasts "no API calls to external services." Obsidian-clipper-grade capture. |
| **Januszczak** | **Yes — the only one** | Real connectors: Gmail + Calendar (via `gws`), Google Drive, Granola transcripts (via **MCP**), WhatsApp (local SQLite), Google Tasks, Readwise. ETL: connect → fetch → normalize → **stage as JSON** → human-review → commit. |
| **Google OKF** | **N/A (format)** | Not an integrator, but *designed for* multi-producer exchange; ships one demo producer (BigQuery→OKF). The interchange layer you'd standardize on if many connectors wrote into one base. |
| **brain.md** | **No, by design** | Ingests the project's own code/git/docs and conversations you feed it. No external SaaS connectors, no MCP. |

**Takeaway:** of the four, only Januszczak's crm-llm actually behaves like an integration
hub — and it's a single-user, unlicensed, ~2-star personal project. **Nobody in this
cohort has built multi-source integration as a productized, provenance-preserving,
analytics-ready capability.** That is genuine whitespace, and it validates your instinct:
the raw-record data-lake + offline processing is exactly the layer the popular
markdown-wiki projects skip. (The caution: this is *also* precisely what Customer Data
Platforms and Salesforce already do — so on integration you compete with CDPs, not with
these hobby repos. Your edge is doing it with *visible provenance* into a *legible,
agent-first* artifact. See [`data-integration.md`](data-integration.md).)

---

## Similarities, differences, pros/cons, use cases

**Axes of difference:**
- **Domain:** Aakeeo & Januszczak = CRM; OKF = data/analytics catalog; brain.md = coding-decision memory.
- **Artifact:** Aakeeo = template repo (no code); Januszczak = Python app; OKF = a spec + reference impls; brain.md = a Node CLI + skills.
- **Edges:** untyped links everywhere *except* Januszczak (typed, business-logic-enforced).
- **Provenance rigor:** brain.md (`compiled_truth`+`timeline`, atomic) and Januszczak (JSON staging, source-ref, observed/inferred discipline) are strict; Aakeeo casual; OKF optional (`# Citations`, `log.md`).
- **Integration:** Januszczak ≫ OKF (format) > Aakeeo ≈ brain.md (none).
- **Backing/maturity:** OKF (Google, formal spec) and brain.md (MindMux, Apache-2.0) are backed; Aakeeo is a consultancy's MIT marketing artifact; Januszczak is one person's unlicensed system.

**Pros / cons / best use (one line each):**
- **Aakeeo** — *Pro:* dead-simple, great Obsidian UX, private. *Con:* no integrations, single-user, non-deterministic. *Best:* solo operator who wants pipeline from notes they'd write anyway.
- **Januszczak** — *Pro:* real multi-source ingestion, rich typed schema, human-in-the-loop staging. *Con:* single-user, no license, rough edges. *Best:* a technical solo advisor/investor — and a *reference architecture* for connector-driven, review-gated ingestion.
- **OKF** — *Pro:* vendor-neutral spec, simple, Google-backed, built for exchange. *Con:* not an app; untyped edges; draft. *Best:* the interchange format to adopt *underneath* a multi-source system.
- **brain.md** — *Pro:* zero-dep, agent-agnostic, elegant audit model. *Con:* narrow (coding decisions), no connectors. *Best:* coding-agent memory — and the cleanest provenance pattern to borrow.

---

## Traction (popularity), as of mid-2026

Numbers are approximate (GitHub's public counters were returning inconsistent values when
sampled; treat as order-of-magnitude, and the *tiers* as the reliable signal).

| Project | ~Stars | Signal |
|---|---:|---|
| Karpathy "LLM Wiki" gist | ~41,000 | The origin; HN 296 pts. A phenomenon, not a product. |
| getzep/graphiti | ~26,000 | Venture-backed (Zep, YC W24); temporal-KG memory. |
| tobi/qmd | ~26,000 | Built by Shopify's CEO; local markdown search; plugin ecosystem forming. |
| topoteretes/cognee | ~17,000 | **$7.5M seed**; named production users (Bayer, Knowunity, U. Wyoming). |
| GoogleCloudPlatform/knowledge-catalog (OKF) | ~6,000 | Google-backed; ~2 months old; a fast-growing but young standard. |
| basicmachines-co/basic-memory | ~3,000 | Paid cloud tier; active Discord. |
| mindmuxai/brain.md | ~200 | Weeks old; promising but embryonic. |
| Hosuke/llmbase, expo-llm-wiki | ~15–40 | Solo hobby repos. |
| **jjanuszczak/crm-llm** | **~2** | Actively developed, essentially unknown. |
| **Aakeeo/llm-wiki-crm** | **~0** | Influential *blog post*; minimal repo. |

**Verdict on popularity:**
- **The "markdown CRM" niche specifically has near-zero traction** (Aakeeo + Januszczak ≈ 2 stars combined). The one CRM-flavored Show HN that *did* land (~260 pts) framed itself as a *Karpathy LLM-wiki*, not a "markdown CRM" — the pull is in the wiki framing, not the CRM framing.
- **The money and adoption are in agent-memory infrastructure** (Graphiti, Cognee, Basic Memory) — funded, and the only category with *named production users* (Cognee).
- **OKF is a credible, fast-growing but v0.1 standard** riding Google's distribution.

What this means for you: the idea is early and unproven *as a category*, which is both
risk (no validated demand for "markdown CRM" per se) and opportunity (nobody owns the
provenance-first, integration-real, analytics-ready lane). Lead with the durable value
(trustworthy, integrated, agent-legible customer data), not the "markdown" framing that
the market has so far met with a shrug.

*Sources: the four projects' blogs/repos/specs; GitHub metadata; HN item ids 47640875,
47721153, 47899844; Cognee funding + production-user posts. Full list in
[`research-and-design-review.md`](research-and-design-review.md).*
