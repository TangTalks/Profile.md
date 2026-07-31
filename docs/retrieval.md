# Retrieval

## The scale caveat
Karpathy's index-first approach ("read `index.md`, then drill in") is explicitly a
*"~hundreds of pages"* technique. A mid-market CRM is 10k–1M+ contacts. At that scale
a flat index collapses and "grep the vault" is slow and token-expensive. Retrieval,
not write-structure, is what dominates cost and quality at scale.

## Recommended tier
Provide **hybrid retrieval** from the start for anything beyond a small tenant:
- **Lexical** (BM25 / SQLite FTS5) + **semantic** (on-device embeddings), fused with
  reciprocal-rank fusion, optional LLM re-rank.
- Exposed as a **CLI** (agents shell out) and an **MCP server** (native tool).
- `index.md` becomes a **routing file** (one line per concept) plus per-segment
  sub-catalogs — a map, not something to scan.

Reference option: [qmd](https://github.com/tobi/qmd) (local BM25 + vector + rerank,
CLI + MCP). Production reports cite ~1 ms keyword / ~350 ms hybrid at a few thousand
pages using FTS5 + on-device vectors.

## Progressive disclosure (token hygiene)
The dominant token cost in practice is **repeated context loading**, not reasoning.
So: **search → expand one level of a page's structure → read only the needed
section.** Don't let the agent read whole profiles or grep to find relevance. Keep
narrowing off the orchestrator's context (subagents or a deterministic CLI call).
Focused section retrieval is reported ~15× cheaper than dumping a page and ~23×
cheaper than grep-and-read.

## Why the compiled profile still helps
Because L2 already did the synthesis and resolution, retrieval returns *one
compounded, provenanced profile* instead of scattered raw chunks — fewer tokens, no
re-derivation, and a citable trust surface. RAG over raw sources re-derives on every
query; a maintained profile does not.
