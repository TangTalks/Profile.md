# OKF interoperability

Entity.md is a **strict superset of [OKF v0.1](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md)**.
Every Entity.md entity file is a valid OKF Concept, so it interoperates with the OKF
ecosystem for free, and Entity.md's additions live in places OKF ignores by spec.

## What OKF gives us (and we keep)
- A **Knowledge Bundle** = a directory of Markdown files. A **Concept** = one file;
  its **Concept ID is its path minus `.md`**.
- Exactly **one required frontmatter field: `type`**.
- **Untyped Markdown-link edges**; reserved `index.md` and `log.md`.
- **Permissive consumption:** consumers MUST tolerate unknown types, unknown
  frontmatter keys, and dangling links.

## What OKF explicitly leaves out (our whitespace)
OKF's own non-goals: no fact-level **provenance**, no **versioning** of individual
facts (only the spec is versioned; `log.md` is optional prose), no **entity
resolution**, no **typed edges**, no **analytics**. These are precisely Entity.md's
value-add.

## How we extend without breaking OKF
- **Namespaced frontmatter.** All Entity.md fields live under `profile:`. An
  OKF-only tool sees a valid Concept with a `type` and ignores the rest; a Entity.md
  tool reads `profile.attributes` (per-field provenance), `profile.identity`
  (resolution keys), etc.
- **Typed edges that stay valid Markdown.** `- works_at [[target]]` is a normal
  Markdown list item + link to an OKF consumer; the `works_at` label is the edge type
  to a Entity.md consumer. Bare links remain untyped `relates_to`.
- **Structured provenance under an OKF `log.md`.** The human-readable `log.md` stays
  OKF-conformant; the machine-parseable event log lives under `_raw/` (a Entity.md
  addition OKF tools simply don't traverse).
- **Analytics/retrieval are outside OKF's scope**, so there's no conflict — they read
  derived artifacts, not the bundle format.

## Degradation contract
Open a Entity.md file in an OKF-generic viewer → you get a readable entity page with
a `type`, a title, prose, and a link graph. Open it in a Entity.md tool → provenance,
resolution, typed edges, and analytics become machine-usable. Nothing breaks either way.

## Why embrace/extend beats going independent
Reinventing the Markdown format forfeits interop with the only real format standard
(and its second implementor, `core-okf`) for zero upside — the whitespace is entirely
*above* the format. Pin `okf_version` since OKF is v0.1/draft, and keep a Entity.md
validator for the stricter invariants OKF-generic consumers won't enforce.
