# Is a markdown-based CRM a good idea?

Short answer: **yes for a specific niche, no outside it — and the deciding variable is not
"AI vs. database" but the number of concurrent writers and the strength of your
reporting/compliance requirements.**

## First, a correction about the HN thread

The thread you referenced — ["Ask HN: Is a purely Markdown-based CRM a terrible idea?
Optimized for LLM agents"](https://news.ycombinator.com/item?id=47721153) (by
dmonterocrespo, Apr 2026) — is **not** a debate. Verified against two independent APIs, it
has **1 point and exactly one comment**. It's a well-posed question that got almost no
attention (itself a small signal about market pull for the "markdown CRM" framing). The
OP's design: everything is a markdown file + YAML frontmatter, **Redis is only an index**
that re-indexes on change, and an LLM agent is the "backend/OS" that updates summaries and
follow-ups when idle. The OP candidly lists the risks: file locks on concurrent edits,
concurrency bottlenecks, OS inode limits at scale, and no ACID.

The single reply (user *noemit*) is the sharpest point against the premise:

> "It's more efficient for models to write **queries** than to read large(ish) documents…
> AI-native apps with longevity will prioritize **token-efficiency** — and queries do that."

That's correct, and notably your own `CLAUDE.md` already agrees (its retrieval-tier and
token-hygiene rules exist precisely to avoid reading whole profiles).

The substantive discussion actually lives around the *same idea* elsewhere — Karpathy's
LLM-wiki thread, practitioner blogs, and the Obsidian community — which is where the pros
and cons below come from.

## The case FOR (from people who built it)

- **Adoption beats schema — the killer argument.** A 15-year CRM consultant ([aakeeo](https://www.aakeeo.com/blog/llm-wiki-crm)) argues most CRMs fail not from scale but because *nobody enters data* — "pipelines become fiction." Writing one natural-language note and letting the LLM explode it into linked records removes the data-entry friction that kills CRMs. "Current-but-fuzzy" data beats "pristine-but-empty."
- **Durability / "file over app."** Plain text survives model, tool, and vendor changes ([Simon Späti](https://www.ssp.sh/brain/managing-my-business-with-obsidian/), who ran his business CRM in Obsidian for 1+ year; [Januszczak](https://januszczak.org/lab/crm-llm/)).
- **Transparency & auditability.** Git diffs and human-readable records beat opaque SaaS/RAG state.
- **Composability & personalization.** Once the CRM is structured files, many specialized agents can operate on it, and it can encode one operator's idiosyncratic model (relationship warmth, deal nuance) that generic CRMs flatten.
- **Local-first / privacy.** Data never leaves the machine.

## The case AGAINST (concrete failure modes)

- **Token efficiency:** reading whole files to answer a narrow question is expensive; queries return just the relevant rows. Needs a real index, not full-file reads.
- **Non-determinism = compliance risk:** the same input processed twice can differ — a non-starter for regulated firms.
- **Multi-user concurrency is the true wall:** "two people editing the same deal = chaos." The moment you need multi-user access, permissions, audit trails, and conflict resolution, "you're building an application whether you planned to or not."
- **Reporting/relational queries:** CRM work is relational ("all open deals over $50k where the champion left"). In the Obsidian world, [Dataview only reads YAML frontmatter and links must live outside it — so you duplicate data](https://forum.obsidian.md/t/structuring-crm-data-in-a-note-front-matter-vs-note-content/17128). Aggregate/relational reporting is awkward without a real query engine.
- **Scale/ops:** inode limits, no ACID, context-window pressure past a few hundred entities.

## The crossover point

Markdown-native works up to roughly **a handful of concurrent users and low-thousands of
records with human-in-the-loop reporting.** Beyond that — many simultaneous writers,
strict/audited reporting, regulatory compliance, enterprise permissioning — a
database-backed CRM wins decisively. Practitioners consistently name **~50 users** or the
onset of **RBAC / audit-log / compliance** needs as the line.

## The architecture everyone converges on (and what it means for you)

Nobody who has actually run this recommends a *purely* markdown CRM at scale. The mature
pattern is a **hybrid**:

1. **Markdown/Git** as the human- and agent-readable memory + capture substrate.
2. **A real index** (SQLite/BM25/Redis) for token-efficient retrieval — not full-file reads.
3. **Deterministic "skills/scripts"** for state transitions and reporting.
4. **A human approving agent-staged changes** — never blind rewrites.

That hybrid is *exactly* your architecture: immutable raw log → deterministic
materialization/survivorship → columnar analytics for reporting → hybrid retrieval →
human edits as events. So the honest verdict for your project: **don't pitch a "purely
markdown CRM."** Pitch the hybrid — markdown/agent-legible on the surface, real
data-engineering underneath — and be explicit that markdown is the *interface and memory
layer*, not the query/reporting engine. That framing sidesteps every objection above and
is the only version practitioners endorse.

*Sources: [HN 47721153](https://news.ycombinator.com/item?id=47721153) (1 pt, 1 comment,
API-verified) · [related Show HN 47899844](https://news.ycombinator.com/item?id=47899844)
· [aakeeo](https://www.aakeeo.com/blog/llm-wiki-crm) · [Januszczak](https://januszczak.org/lab/crm-llm/)
· [Späti](https://www.ssp.sh/brain/managing-my-business-with-obsidian/) · [Obsidian forum](https://forum.obsidian.md/t/structuring-crm-data-in-a-note-front-matter-vs-note-content/17128).*
