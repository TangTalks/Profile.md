# Use cases — what the Entity.md substrate does and doesn't enable

A critical, cited assessment of whether the Entity.md stack (L0 bitemporal event log → L1
entity resolution → L2 golden-record profile → L3 typed graph → L4 columnar analytics)
actually helps the three use cases you named — **(1) better information retrieval, (2)
recommendations / lookalike audiences, (3) recommended actions** — plus the other
high-value use cases it enables.

**The one-sentence pattern to remember:** this substrate reliably fixes **data-quality,
identity, provenance, and correct as-of-time joins**; it does **not**, on its own, solve
**causal-inference** problems. Grade every use case by which of those it needs.

---

## (1) Better information retrieval — verdict: clear yes, with scope

Naive RAG-over-raw-docs retrieves top-k text chunks by embedding similarity. It fails in
three ways the substrate directly attacks: an entity's facts are **scattered** across
email/CRM/transcripts (chunking fragments them and returns near-duplicates); **global /
sensemaking** questions ("what themes recur across our enterprise deals?", "which accounts
resemble X?") are query-focused *summarization*, not retrieval; and raw sources **conflict**,
so the model silently reconciles at generation time — where hallucination enters.

Microsoft **GraphRAG** is the strongest evidence the reframing matters: an LLM-built entity
graph + hierarchical (Leiden) community summaries beat vector RAG on answer
**comprehensiveness (72–83% win rate)** and diversity for global questions on ~1M-token
corpora, and root-level community summaries delivered most of that at **>97% fewer context
tokens** than map-reduce over raw text ([Edge et al. 2024, arXiv 2404.16130](https://arxiv.org/abs/2404.16130)).
Entity.md is essentially a *hand-authored, provenance-tracked* version of that index — L1
gives the resolved entities GraphRAG must infer; L2 is a curated community-of-one summary.

The most under-rated benefit is **grounding/faithfulness**. RAGAS defines faithfulness as
the fraction of answer claims supported by context ([Es et al. 2023, arXiv 2309.15217](https://arxiv.org/abs/2309.15217));
a single reconciled record with per-field provenance gives the model less to get wrong and
makes every field citable to its L0 source. HybridRAG (NVIDIA + BlackRock) reports
KG-augmented retrieval at **faithfulness 0.96 vs 0.94** for vector RAG on financial QA
([arXiv 2408.04948](https://arxiv.org/abs/2408.04948)); KGs are now used as ground truth for
hallucination benchmarks precisely because a structured fact is checkable.

**Retrieval architecture on our model — a tiered router, not graph-only:**
1. **Route by question type.** Single-entity/point lookup → read the L2 profile (or an L4 row); comparative/segment/multi-hop → graph + community summaries; "what changed / this morning" → query the **L0 event log** directly.
2. **Entry-point resolution.** Vector + full-text index over **L2 profiles and entity names** (not raw L0 chunks) to find seed nodes; normalize scores before fusing vector/FTS/graph.
3. **Expand one hop** over L3 typed edges (`works_at`, `champion_of`, `competitor_of`) — where the graph earns its keep on multi-hop questions.
4. **Global questions** → retrieve L3 community summaries (map-reduce), à la GraphRAG global search.
5. **Read only the needed L2 section** with provenance into the prompt (the "search → expand one level → read one section" tier in `CLAUDE.md`).

**Where it does NOT help (be honest):** **single-fact lookups** ("what's Jane's title?") —
plain vector/DB retrieval is as good or better, and GraphRAG can lose on precision-of-detail
([RAG vs GraphRAG, arXiv 2502.11371](https://arxiv.org/abs/2502.11371)); **freshness** — L2/L3
are stale until re-materialized, so for "what happened this morning" hit L0; **data never
synthesized** — if a fact was never extracted into an event/edge, graph traversal can't find
it, so keep a raw-chunk fallback index. And full GraphRAG-style indexing is many LLM calls —
[LazyGraphRAG](https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/)
matches global-search quality at ~0.1% of indexing cost by deferring LLM work to query time,
which argues for materializing L2/L3 **eagerly for hot entities, lazily for the long tail.**

**Unique enablement vs. a warehouse/vector store:** retrieval over a *provenanced,
reconciled* unit (every value explains itself via `selected_by` + L0 source) and **bitemporal
"what did we believe on date X"** — neither a vector store over raw docs nor a flat CRM can
answer these.

### (1b) Personalized outreach drafting — verdict: yes, one of the most direct wins

Writing a better email is a **retrieval/grounding problem**, and the substrate helps
directly: resolved identity (the right person at the right company), the golden record's
current facts *with confidence levels*, relationship history from the timeline (last touch,
open threads, meeting notes), graph context (champion of which deal; the org's industry and
competitors), and per-field provenance so the agent can cite what it knows and *avoid
asserting low-confidence facts as certainties* — the guardrail against the reputationally
costly hallucinated detail in outreach. Personalization grounded in verified facts beats
template mail-merge, and "grounded in verified facts" is literally what L1/L2 produce.

Two honest caveats: (i) writing *quality* is the model's job — the substrate supplies true
context, not style; (ii) knowing which message **converts better** is a causal question
(§3 below, and the explainer in [`faq-concepts.md`](faq-concepts.md)) — **draft with data,
measure with experiments** (A/B the templates, not the vibes).

---

## (2) Recommendations / lookalike audiences — verdict: yes, but bounded by label & seed quality

**How lookalikes actually work.** Two formulations, usually ensembled: (a) **similarity/kNN
over embeddings** (seed centroid or kNN, rank the market by proximity); (b) **PU-learning /
propensity** (treat closed-won as positives, market as unlabeled, train a classifier, rank by
score) ([PU survey, arXiv 1811.04820](https://arxiv.org/abs/1811.04820)). Pinterest's two-stage
lookalike (global embedding → per-advertiser transfer) with a classifier+embedding ensemble
**beat regression on raw features at every seed size** ([KDD 2019](https://dl.acm.org/doi/10.1145/3292500.3330714));
Tencent's RALM added attention over seeds for real-time serving ([arXiv 1906.05022](https://arxiv.org/abs/1906.05022)).
B2B ICP-fit scoring is the same machinery on firmographic/technographic/intent/engagement
features with a won-opportunity label.

**Does the substrate beat a raw CRM? Yes, for two concrete reasons.** (i) **Model quality is
bounded by feature quality**, and L1 resolution produces exactly the de-duplicated,
multi-source unified records ML wants — the classic look-alike problem is framed as fighting
*extreme feature sparsity* ([Yahoo, PMLR 2016](http://proceedings.mlr.press/v53/ma16.pdf)); a
raw CRM's sparse, duplicated fields cap the ceiling. (ii) The **typed graph adds relational
features** flat vectors miss — PinSAGE (GNN on a 3B-node graph) posted **+150% hit-rate / +60%
MRR** over the best non-graph baseline ([KDD 2018](https://arxiv.org/abs/1806.01973)), and
GraphSAGE gives inductive embeddings that handle new accounts (cold start) ([arXiv 1706.02216](https://arxiv.org/abs/1706.02216)).

**Concretely:** build account embeddings from L2 firmographics/technographics + L4 engagement
aggregates + L3 graph embeddings (node2vec/GraphSAGE); seed = closed-won; score the market
with kNN-in-embedding-space **plus** a gradient-boosted propensity model; file the resulting
audience back as a derived L2 concept so explorations compound.

**Pitfalls — where it gets dangerous:**
- **The graph isn't free lunch.** GNNs sometimes only match XGBoost; a graph-aware logistic regression beat GNNs on most datasets at ~100× less compute ([GLR, arXiv 2411.12330](https://arxiv.org/abs/2411.12330)). Use the graph only where real relational structure exists.
- **Label leakage is the #1 risk — and bitemporality is both the cure and the temptation.** With L0's `valid_from`/`recorded_at` you can *accidentally* build a feature from a post-outcome event and inflate offline accuracy; one audit found leakage in **78% of 50 papers, inflating accuracy a median 12 points** ([arXiv 2311.04179](https://arxiv.org/abs/2311.04179)). Enforce **as-of-time feature cutoffs**.
- **Biased/small seeds.** PU methods assume positives are labeled at random (SCAR); real seed sets violate this, skewing lookalikes ([SAR-PU, ECML-PKDD 2019](https://people.cs.kuleuven.be/~pieter.robberechts/repo/Bekker2019_ECMLPKDD_SARPU.pdf)).
- **Cold-start & popularity bias** over-recommend already-engaged accounts and create feedback loops; **offline metrics (AUC/precision@k) routinely fail to predict online lift** — backtest, then A/B.
- **Privacy.** Cookie loss + GDPR shrink signal; first-party consented data and DP-trained models are the frontier.

**Unique enablement:** *point-in-time-correct* features/labels (bitemporal L0), *resolved*
multi-source features (L1), and *relational* features (L3) — a real edge over CRM-native
scoring. But the lift comes from feature/label discipline and honest evaluation, not a fancy
model.

---

## (3) Recommended actions / next-best-action — verdict: strong substrate, insufficient alone

**The blunt truth:** NBA needs two things the substrate does **not** supply by itself —
**variation in the actions taken** (randomized or propensity-logged) and **overlap** between
historical and proposed actions. Without deliberate exploration and decision-time propensity
logging, every method below degrades into observational curve-fitting, and the failure mode is
expensive and real.

- **Propensity scoring** ("who's likely to convert/churn") is easy and is the *wrong objective*: the highest-risk customers are often the worst targets — targeting on **sensitivity to the intervention** (uplift), not risk, cut churn materially more ([Ascarza 2018, *JMR*](https://journals.sagepub.com/doi/10.1509/jmr.16.0163)).
- **Uplift / causal HTE** is the correct frame: estimate τ(x)=E[Y(1)−Y(0)|X], act on incremental lift. Toolkit: meta-learners (T/S/**X-learner** [Künzel et al., *PNAS* 2019](https://www.pnas.org/doi/10.1073/pnas.1804597116)), **R-learner** ([Nie & Wager 2021](https://arxiv.org/abs/1712.04912)), **causal forests** ([Wager & Athey, *JASA* 2018](https://arxiv.org/abs/1510.04342)), evaluated by the **Qini** coefficient, not AUC — productized in [CausalML](https://github.com/uber/causalml) / [EconML](https://github.com/py-why/EconML). *Needs treated-vs-untreated variation;* on pure observational logs an "uplift" model is a propensity model in disguise.
- **Contextual bandits** (LinUCB, Thompson sampling) are the defensible sequential default; **full offline RL is dangerous** here (distributional shift — the policy over-values actions the logs never covered, [Levine et al. 2020](https://arxiv.org/abs/2005.01643)).
- **Best-time-to-reach-out** is survival analysis / point processes: BTYD (Pareto/NBD, **BG/NBD** [Fader et al. 2005](http://www.brucehardie.com/papers/bgnbd_2004-04-20.pdf)), Cox/AFT hazards, self-exciting **Hawkes** and **neural temporal point processes** ([Du et al., KDD 2016](https://www.people.mpi-sws.org/~manuelgr/pubs/rmtpp.pdf)). These predict a **rate/hazard/intensity — a distribution over time**, never "reach out at 2:47pm Thursday." Sparse B2B touch logs violate neural-TPP data assumptions.
- **Scheduling under constraints** (contact-fatigue caps, budget, channel capacity) is a **mixed-integer program** — NP-hard, and only as good as the expected-value matrix fed in ([Nobibon et al., *EJOR* 2011](https://doi.org/10.1016/j.ejor.2010.10.019)).

**Why NBA is hard to *evaluate*.** You can't A/B every candidate policy, so you estimate a new
policy's value from logs of the old one — **off-policy evaluation** (IPS/IPW, **doubly-robust**
[Dudík et al. 2011](https://arxiv.org/abs/1103.4601), **SNIPS** [Swaminathan & Joachims 2015](https://proceedings.neurips.cc/paper/2015/hash/39027dfad5138c9ca0c474d71db915c3-Abstract.html)),
which requires **logging propensities at decision time**. The killer: a CRM records *what a rep
did*, not the *probability* they'd do it, and reps never cold-call certain segments — so
support is zero for the very actions a new policy wants. Across 15 Facebook RCTs (500M users),
observational methods **failed to recover experimental ad lift even after conditioning on
thousands of behavioral variables** ([Gordon et al., *Marketing Science* 2019](https://pubsonline.informs.org/doi/10.1287/mksc.2018.1135)).
And your **own past actions are a confounder** — accounts look "engaged" because reps worked
them, so a naive model recommends contacting the already-contacted (feedback loop).

**What to add to the data model to make NBA real:** (i) use **L0 bitemporality for correct
as-of-time features** (the substrate's single biggest NBA contribution — kills temporal
leakage); (ii) add an explicit **treatment/exposure log** as a first-class L0 source recording
*action taken* and *decision-time propensity*; (iii) deploy a **contextual bandit with a small
forced-exploration budget** so future logs have overlap, build uplift models only where
holdout variation exists, and feed expected values into a constrained scheduler; (iv) evaluate
with doubly-robust/SNIPS OPE. **Realistic:** incremental-lift targeting and send-time
*ranking* with modest, measurable gains. **Hype:** "the AI computes the optimal next action"
over passive logs with no exploration.

---

## (4) Other high-value use cases, ranked

1. **Golden-record / dedup / entity-resolution-as-a-service — strongest.** This is what the substrate *is*. Core tech: record linkage (Fellegi–Sunter; [Splink](https://github.com/moj-analytical-services/splink), [Zingg](https://github.com/zinggAI/zingg)). Uniquely provides **reversible, event-sourced merges/splits with per-field provenance** — auditability competitors lack. Still hard: the precision/recall tradeoff; blocking caps recall.
2. **Compliance / audit / GDPR provenance & right-to-erasure — very strong, structurally.** The bitemporal, named-source, per-field-provenance design is near-purpose-built for [GDPR Art. 30](https://gdpr-info.eu/art-30-gdpr/) records and Art. 5(2) accountability; the immutability-vs-[erasure (Art. 17)](https://gdpr-info.eu/art-17-gdpr/) tension is handled by **crypto-shredding** ([NIST SP 800-88](https://csrc.nist.gov/pubs/sp/800/88/r2/final) recognizes Cryptographic Erase). Caveat: **legally unproven at the edges** — no GDPR article names crypto-shredding and no EU court has ruled key-destruction satisfies Art. 17. Defensible engineering, not settled law.
3. **Knowledge-graph NL Q&A ("which accounts have a champion who changed jobs?") — strong, distinctive.** Multi-hop queries are where flat top-k is weakest and L3 shines. Better still, this exact query is answerable by a **plain bitemporal graph query** (an `employment.company` edge whose `valid_to` closed while a `champion_of` edge stays open) — no LLM needed, more reliable. *The bitemporal graph is the real asset; the GraphRAG-LLM layer is optional and somewhat oversold* ([independent eval](https://arxiv.org/abs/2502.11371)).
4. **Automated CRM hygiene + autonomous agent workflows — strong on hygiene, cautious on autonomy.** Auto-updating stale records, filling fields, flagging drift falls straight out of L0 ingest + the "no in-place truth" rule (the "stop doing data entry" win). Every agent edit is a reversible, attributed event — a real safety property. But autonomous *outreach* compounds the NBA problem (you're now *taking* the confounded actions) — gate sends behind human approval.
5. **Churn & expansion/upsell prediction — solid but bounded.** Standard stack (GBTs on RFM + engagement; survival for *when*); the substrate supplies **leakage-safe as-of-time labels**. But prediction ≠ prevention — risk-ranking is the wrong target ([Ascarza 2018](https://journals.sagepub.com/doi/10.1509/jmr.16.0163)); couple to uplift.
6. **Conversation / relationship intelligence — high value, mostly complementary.** Transcripts are a named L0 source; mining them for deal risk/buying signals is proven ([Gong](https://www.gong.io/)). Uniquely, transcript facts become provenance-tracked events tied to resolved entities. But the hard NLP is the incumbents' moat, not the substrate's.
7. **ICP discovery & segmentation — moderate.** Clean, resolved, enriched entities + graph context make clustering/segmentation straightforward over a *deduplicated, provenanced* population — but the method is standard warehouse analytics; the substrate improves inputs, not technique.
8. **Data-enrichment arbitrage — moderate and underrated.** Because L0 ingests multiple named vendors with confidence + survivorship, you can **measure each vendor's accuracy over time** against observed ground truth and buy only what wins — provenance as a procurement signal. Needs a ground-truth signal; watch vendor ToS on re-use.
9. **Sales coaching — moderate, derivative.** Rides on conversation intelligence; inherits NBA's confounding when it claims *what works*. Fine as reporting, weak as causal guidance.
10. **Revenue forecasting — weakest; be skeptical.** Bottoms-up CRM pipeline forecasts are notoriously unreliable, and optimistic human adjustments usually *worsen* accuracy. The substrate gives cleaner inputs and honest as-of-time backtesting, but the unreliability is structural/behavioral. Deliver calibrated **ranges** + pipeline-hygiene diagnostics, distrust point forecasts.

---

## Bottom line

The substrate's highest, most defensible value lands where **identity, provenance,
auditability, and correct as-of-time joins are the product**: golden records/dedup,
GDPR/audit, bitemporal graph Q&A, CRM hygiene, and better *retrieval* and *feature/label
construction* for recommendations. For **NBA specifically**, it supplies the plumbing but not
the causal ingredients — add a treatment/exposure log and deliberate exploration, or the
recommendations collapse into the observational trap Ascarza and Gordon et al. show is costly.
Across the board: **this reliably fixes data-quality and provenance problems; it does not, on
its own, solve causal-inference problems.** Be a skeptic wherever a claim depends on inferring
the effect of an action from history in which that action was never randomized.

*(Evidence-quality note: the GraphRAG/HybridRAG headline numbers are authors' own,
single-domain, LLM-as-judge benchmarks — directionally strong, not independently replicated;
the most neutral "when each wins" source is [arXiv 2502.11371](https://arxiv.org/abs/2502.11371).)*
