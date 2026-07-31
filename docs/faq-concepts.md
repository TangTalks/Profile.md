# Concepts FAQ

Plain-language answers to the "wait, why is that hard / what is that?" questions. Where
your instinct is right, this says so, then draws the line at the part that actually bites.

---

## What is declarative survivorship?

When several sources assert different values for the same field — LinkedIn says a contact's
title is "VP, Data Platform," Clearbit says "Director," a colleague typed "Head of Data" —
something has to decide **which value the profile shows**. In Master Data Management that
decision is called **survivorship** (the "surviving" value of the golden record).

- **Imperative / ad-hoc survivorship** = a human or an LLM eyeballs it and edits the field. Fast, but non-reproducible: you can't explain *why* a value is shown, and you can't rebuild the profile from the sources.
- **Declarative survivorship** = you write the decision as **rules/config**, and a deterministic function applies them. Example (from [`../schema/ontology.seed.yaml`](../schema/ontology.seed.yaml)):

  ```yaml
  job_title:
    - prefer: { assertion_type: human }     # a human override always wins
    - prefer: { source: linkedin }          # else the freshest LinkedIn value
      strategy: most_recent_valid
    - strategy: highest_confidence          # else the highest-confidence vendor
  ```

Common rule types: **source priority** (trust the CRM for stage, the vendor for firmographics),
**recency** (most-recent valid value), **confidence** (highest-confidence wins),
**completeness** (prefer the non-empty/longer value), **aggregation** (sum, union, most-frequent),
and **hard overrides** (a human correction beats everything).

**Why it matters to this project.** Entity.md's core promise is that the profile is a
*reproducible projection* of an immutable log. Survivorship is the function that turns
"many conflicting events" into "one displayed value." If that function is declarative, the
profile is (a) reproducible — delete it, re-run, get the same file; (b) explainable — each
value records `selected_by`; (c) consistent — the same rule everywhere, not a person's mood.
If it's ad-hoc editing, you've quietly destroyed the reproducibility and provenance you
claimed. This is the difference between a *system of record* and a *folder of notes*.
(MDM background: [survivorship / golden record](https://dataladder.com/guide-to-data-survivorship-how-to-build-the-golden-record/).)

---

## Why is a bitemporal ledger hard? Isn't it just two timestamps?

You're **mostly right about storage**: if you already have an append-only event log,
recording valid time (from the record/claim) and transaction time (auto-stamped on write)
is genuinely easy — two columns. Concede that. The hardness is **not** storing two
timestamps; it's everything that the two axes then imply:

1. **Valid time is often unknown or wrong.** Sources rarely tell you *when a fact became true*. Gmail gives you send time (≈ when you observed it), not "her title changed on March 1." So `valid_from` is frequently an approximation or an inference — and the whole point of valid time is undermined if you just copy the ingestion timestamp into it.
2. **Interval bookkeeping, not points.** Facts are true over *intervals*. A new value must **close the previous interval** (`valid_to`), and retroactive corrections create **overlaps and gaps** you have to resolve. Managing overlapping/adjacent validity periods correctly is the classic bitemporal complexity, not an afterthought. ([systematic review](https://link.springer.com/article/10.1007/s42488-026-00162-x); [temporal primary keys](https://lord.technology/2025/01/28/understanding-temporal-primary-keys.html))
3. **"As-of" queries on two axes + temporal joins.** "What did we believe her title was on the day we sent that email?" is a two-axis as-of query. Joining two entities each "as of" a time (a **temporal join**) is notoriously tricky and only partially supported even in SQL:2011 databases. ([XTDB on bitemporality](https://v1-docs.xtdb.com/concepts/bitemporality/))
4. **It infects the layers above it.** If facts are time-varying, then the *profile itself* is time-varying: "the profile as of March" means replaying **survivorship as-of March**. So materialization and analytics must become time-parameterized to be fully correct — the two timestamps quietly turn your projection and your reporting into temporal computations.
5. **It interacts with entity resolution.** Merges and splits change *which entity a fact belongs to* over time — so identity itself becomes temporal, and "what did we know about this entity as of T" must account for merges that happened after T.

**So:** the data model is a weekend; *correct temporal semantics across corrections,
intervals, joins, survivorship, and resolution* is the multi-month part. For v0.1, storing
both timestamps and supporting simple "current value" + "supersedes" is the right 80/20;
just don't assume the last 20% (as-of queries, interval math, temporal joins) is free.

---

## Why is columnar analytics hard? Can't an LLM just turn records into Parquet?

Again, **partly right**: for a *bounded, well-understood* set of fields, having an LLM (or
better, deterministic parsers) extract values into columns and querying that with DuckDB is
genuinely easy and is the right pattern. The small-files problem is solvable with
compaction. Where "then analytics is easy" breaks down:

1. **You must define the schema — and it drifts.** "Structured columns" presupposes you decided what the columns are (Is employment one field or a history? Is "industry" one value or many?). Sources disagree; the schema evolves; every change forces re-extraction/migration. This is the taxonomy-drift problem wearing a tabular hat.
2. **LLM extraction is unreliable and expensive at scale.** LLMs hallucinate, are non-deterministic (same input → different columns across runs), and are bad at exact numbers/currency. Reported failure onset around **~500 extracted data points per pass**, plus latency/cost from token-by-token decoding of values that could be copied verbatim. Production pipelines need confidence scoring + human review for low-confidence extractions. ([Veryfi on extraction hallucinations](https://www.veryfi.com/data/ai-hallucinations/); [enterprise hallucination](https://www.glean.com/perspectives/when-llms-hallucinate-in-enterprise-contexts-and-how-contextual-grounding); [hybrid OCR-LLM at scale](https://arxiv.org/pdf/2510.10138)) Non-determinism also means the columnar table isn't reproducible unless you **cache the extraction as events** — which is just… the log again.
3. **Entity resolution must happen *first*, or the numbers are wrong.** "Revenue by account" double-counts if "Acme" and "Acme Inc." are two rows. The hard upstream problem (resolution) silently corrupts the "easy" analytics if skipped.
4. **Keeping the table in sync is a pipeline problem.** The columnar layer is a *projection* of a changing log: incremental updates, late-arriving data, corrections, and erasure (crypto-shred) all have to flow through. That's CDC + incremental materialization, not a one-time export.
5. **Metric correctness.** ACV/LTV/attribution definitions are subtle; garbage-in from extraction errors corrupts them silently, so you need data-quality tests and definitions-as-code.
6. **"As-of" reporting** (pipeline as of last quarter) needs the *historical* state, so the columnar layer ideally is temporal/snapshotted too (ties back to bitemporality).

**So:** "LLM → Parquet → analytics" is a real and useful *slice*, but the hard parts are
schema governance, extraction reliability/cost/reproducibility, doing resolution first, and
keeping the projection continuously in sync — not the DuckDB query at the end. Prefer
**deterministic parsers for structured fields**, reserve the LLM for genuinely unstructured
inputs, and treat the columnar table as a rebuildable projection of the log.

---

## What is OKF, and how do we conform to it?

**OKF = Open Knowledge Format**, a vendor-neutral spec from Google Cloud (June 2026) for
representing knowledge as a **directory of markdown files with YAML frontmatter**, so
different producers and agents can exchange knowledge without translation.
([SPEC](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md))
(Note: it's **OKF**, not "OKR" — OKR is the unrelated goals framework.)

The whole spec is small:
- A **Knowledge Bundle** = a directory tree of markdown files.
- A **Concept** = one file; its **ID is its path minus `.md`** (`people/jane.md` → `people/jane`).
- Frontmatter requires **exactly one field: `type`** (a free string). `title`, `description`, `tags`, `timestamp`, `resource` are recommended.
- **Edges are plain markdown links** (untyped — the relationship kind is in prose).
- Reserved files: `index.md` (catalog) and `log.md` (history).
- **Consumers must tolerate** unknown types, unknown frontmatter keys, and broken links.
- **Explicit non-goals:** no fixed taxonomy, no provenance-as-data, no versioning of facts, no entity resolution, no typed edges, no analytics.

**How Entity.md conforms (and extends).** Every Entity.md entity file is already a valid
OKF Concept, so conforming is nearly free:
- Keep the **directory-of-markdown + `type` frontmatter + path-as-ID** shape (we do).
- Put **all Entity.md-specific fields under a namespaced `profile:` key**, which OKF consumers ignore by spec — that's where provenance, identity, and survivorship metadata live.
- Keep **typed edges as valid markdown** (`- works_at [[target]]`): an OKF tool sees a normal link; a Entity.md tool reads the `works_at` type.
- Keep OKF's `index.md`/`log.md`; put the machine-parseable event log under `_raw/` (OKF tools simply don't traverse it).
- Analytics/resolution/retrieval are OKF **non-goals**, so adding them creates no conflict.

The payoff: interoperability with the OKF ecosystem for near-zero cost, and honest framing
— you're not inventing a format, you're adding the CRM-grade layer OKF deliberately leaves
out. Full mapping in [`okf-interop.md`](okf-interop.md). Because OKF is v0.1/draft, pin the
version (`profile_spec`, `okf_version`) and keep your own validator for the stricter
invariants OKF-generic consumers won't enforce.

---

## Why doesn't better data solve causal-inference problems?

Because the substrate records **what happened**, and a causal question asks **what would
have happened under a different action** — the *counterfactual* — which is never in the
log, no matter how clean, resolved, and bitemporal the log is. For any given account you
either called or didn't; you never observe both outcomes. That's the "fundamental problem
of causal inference," and no amount of storage quality supplies the missing half.

**The CRM-shaped example.** Reps call the leads that already look promising. The log then
shows *called leads close 3× more often*. A model trained on that log concludes calling
causes closing and recommends calling more — but much of the gap is **selection**: those
leads would have closed anyway. Act on the model and you (a) spend effort on sure-things
and (b) starve exactly the accounts where a call would have *changed* the outcome — the
ones uplift modeling exists to find. Worse, recommendations create a **feedback loop**:
if agents contact whoever the model scores highly, next quarter's log shows those accounts
engaged, "confirming" the model whether or not it caused anything.

**Scale doesn't rescue you.** Across 15 large randomized Facebook ad experiments,
observational methods conditioning on *thousands* of behavioral covariates still failed to
recover the experimentally measured lift ([Gordon et al., *Marketing Science* 2019](https://pubsonline.informs.org/doi/10.1287/mksc.2018.1135)).
More rows and more features do not remove confounding.

**What actually fixes it: create the missing variation.** Holdout groups, randomized
experiments, or a contextual bandit with a small exploration budget — plus logging every
action *and its decision-time probability* so off-policy evaluation is possible later. The
substrate is the right *place* to record those treatments/exposures and to build
leakage-free as-of-time features (necessary plumbing, and genuinely valuable), but the
causal *information* has to be generated by occasionally acting differently — it cannot be
retrieved from history in which the action was never varied.

**Rule of thumb.** "What is true about this account?" is a **data problem** — the substrate
solves it. "What should I do to this account, and did it work?" is a **causal problem** —
it needs experimentation discipline layered on top. (Note this does *not* apply to
generation tasks like drafting an email: writing a well-grounded, personalized draft is a
retrieval problem the substrate directly improves; knowing which draft *converts better*
is the causal part. See [`use-cases.md`](use-cases.md).)
