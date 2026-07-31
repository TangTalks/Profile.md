# Provenance & versioning

Provenance is Entity.md's headline feature and the thing incumbents do only
partially. Doing it *correctly* means three things the naive "SCD-2 + git" story
misses.

## 1. Bitemporality (not one timestamp)
Every event records **two** times:
- `valid_from` / `valid_to` — **valid time**: when the fact was true in the world.
- `recorded_at` — **transaction time**: when the system learned it.

This lets you answer both "what was Jane's title *as of* March?" (valid time) and
"what did we *believe* her title was on the day we sent that email?" (transaction
time), and to record **retroactive corrections** (a vendor backdating a fact) without
losing the earlier belief. A single git commit timestamp collapses these and cannot
answer either question — so git is a convenience mirror, not the system of record.

*Is this hard? Storing two timestamps is not — concede that. The hardness is that valid
time is often unknown (sources give you observation time, not when a fact became true),
corrections require interval/overlap bookkeeping, two-axis "as-of" queries and temporal
joins are genuinely tricky, and survivorship + analytics then become time-parameterized.
Ship the simple version first; see [`faq-concepts.md`](faq-concepts.md).*

## 2. Three assertion types (not one "edit")
- `observed` — a source stated it (Gmail, Salesforce, Clearbit).
- `inferred` — a derived/LLM judgment (a synthesis, a guessed industry).
- `human` — a person asserted or overrode it.

These carry different trust and different survivorship treatment (e.g. an email may
be `observed`/`human` only, never `inferred`; a human override of a deal amount wins
outright). Collapsing them loses the ability to say *why* a value is shown and *how
much to trust it*.

## 3. Reproducible survivorship (not prose editing)
The displayed value of each attribute is chosen by a declarative, per-attribute
**survivorship policy** ([`../schema/ontology.seed.yaml`](../schema/ontology.seed.yaml)),
so L2 is a deterministic function of L0 + policy. Each surfaced value records
`selected_by`, making the display explainable ("shown because rule R picked event E
from source S"). If you can't reproduce the profile from the log, you don't have a
system of record — you have notes.

## Mapping to W3C PROV
Express lineage in [W3C PROV](https://www.w3.org/TR/prov-overview/) terms so it is
standard and queryable rather than bespoke YAML: an **Entity** (a value), a
**Activity** (an ingest / resolution / survivorship pass), and an **Agent** (a
source / person / model), with `wasDerivedFrom` / `wasGeneratedBy` / `wasAttributedTo`
relations. Entity.md's event fields map directly onto these.

## Precedents to borrow
- **[brain.md](https://github.com/mindmuxai/brain.md)**: atomic "rewrite truth + append timeline" — understanding never changes without a trace.
- **[Graphiti/Zep](https://github.com/getzep/graphiti)**: bitemporal edges; facts are *invalidated, not deleted* (`valid_to` set), so history is preserved and queryable.

## Versioning of the spec
The spec is versioned independently of any bundle (`profile_spec: "0.1"`). Breaking
changes bump the minor version until 1.0; consumers pin the version they support.
