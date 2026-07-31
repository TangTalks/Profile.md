# Naming

**Decision: the project was renamed from the original "Profile.md" to `Entity.md`.**
"Profile.md" collided with live healthcare brands and read as *Medical Doctor*; `Entity.md`
is a descriptive `*.md` *convention* name (naming a format, not trademarking a word), which
is lower-risk and on-brand for an open standard. Be aware `Entity.md` is **not** a defensible
trademark — "Entity" is a common software term (Entity Framework, entity-component-system,
etc.). That's fine for a spec/convention; clear a distinct brand before commercializing.

## Why "Profile.md" was dropped (verified 2026-07)

- **Healthcare brands.** `profilemd.com` (a Maryland cosmetic-surgery / med-spa) and `profilemd.health` ("For Physicians") are live; `profilemed.com` too. "MD" reads as *Medical Doctor*, biasing the name into healthcare and creating trademark risk in that class.
- **Domain taken.** The literal `profile.md` domain is registered (Moldova `.md`, resale-restricted).
- **Generic + crowded.** Descriptive, non-distinctive, and a small entrant in a fast-filling `X.md` convention (`AGENTS.md`, `SKILL.md`, `CLAUDE.md`, OKF's per-concept `.md`).

And the deeper lesson from checking alternatives: **almost every evocative single English
word is already a software company** — **Provenant** (4+ companies, incl. a provenance
platform), **Attest/Attesta** ($85M-funded research firm + a Swiss certifier),
**GroundTruth** (major ad-tech), **Dossier** (fleet/pharma/fragrance). Assume any nice word
is taken until a formal search says otherwise.

## Convention vs. brand

- **Convention name (`Something.md`)** — you're proposing a *format/spec*, not a company. Lower trademark risk; fits "open standard + reference implementation." **This is why `Entity.md` was chosen.**
- **Coined brand (one ownable word)** — needed only if/when this becomes a *product/company*. Must be cleared (USPTO + domain + npm/PyPI + GitHub org). Favor an invented token over a dictionary word.

## The ten candidates, stack-ranked (for reference)

Ranked by fit (covers people **and** orgs **and** deals, evokes provenance/resolution),
distinctiveness, and how well it reads as an open standard. Your two suggestions are
evaluated honestly. **#1 was chosen.**

1. **Entity.md** ✅ *chosen.* Neutral, precise, entity-centric; covers every entity type uniformly; reads like a standard (à la OKF/AGENTS.md); minimal brand baggage. Slightly dry — for an open format, a feature. (Caveat: "Entity" is generic, so not a trademark.)
2. **Dossier.md** — most evocative: a *dossier* is a compiled, multi-source, sourced file on any subject. Cons: "Dossier" as a company is taken (fleet/pharma/fragrance), and a faint *surveillance* connotation for a PII-heavy system.
3. **Ledger.md** — foregrounds the immutable, append-only provenance ledger. Con: "Ledger" is a well-known crypto-wallet trademark — fine for a file convention, risky as a company.
4. **Canon.md** — "the canonical record" / golden record; elegant. Con: Canon (cameras) as a company; fine as a `*.md` convention.
5. **Trace.md** — provenance/lineage in one syllable. Clean; "trace" is common (some collision risk if productized).
6. **Roster.md** — a living roster of relationships; warm and sales-friendly. Slightly narrower connotation.
7. **Source.md** — plays on *single source of truth* + *multi-source*. Nice, but "source" overlaps with source-code and is generic.
8. **Corpus.md** — a curated *body* of entity knowledge; distinctive, scholarly; less intuitive to a RevOps buyer.
9. **Contact.md** *(your suggestion)* — intuitive but **too narrow**: names only contacts, underselling orgs, opportunities, industries, and the graph. Generic/collision-prone.
10. **ER.md** *(your suggestion, "Entity Resolved")* — clever to insiders, but **"ER" is opaque** (reads as *Emergency Room* / *entity-relationship diagram*), hard to say/brand, and meaningless to a sales buyer.

**Honorable mentions:** `Record.md` (too generic), `Graph.md` (undersells provenance),
`Keystone`/`Cornerstone` (taken), `Veritable`/`Credence` (coinable but need clearance).

## If/when you want a coined brand

Expect to invent a token rather than use a dictionary word. Directions worth clearing:
provenance-rooted coinages (e.g. *Provena*, *Provenote*), trust/verification coinages
(*Attestory*, *Credo*), or a portmanteau. **Run a formal USPTO (and CIPO/EUIPO if relevant)
search in the software class, plus domain + npm/PyPI + GitHub-org availability, before
committing** — exactly the step the original "Profile.md" name skipped.

## Bottom line

`Entity.md` is the chosen name for the open spec/repo — safe as a convention, honest about
being generic. Keep "profile" as a common noun for the rendered per-entity document. Defer
an ownable *brand* name until you commit to a product, then clear it properly.
