# Entity resolution

**The problem the file format hides.** "One file per entity" presupposes you already
know that `jane@acme-analytics.com`, "Jane D." from Salesforce, and "J. Rivera" from a
vendor are the same person, and that "Acme", "Acme Inc." and `acme-analytics.com` are
one account. Deciding that is *the* core CRM problem, and Markdown-in-git does nothing
to help. Get it wrong and you get duplicate profiles (silent fragmentation) or bad
merges (silent corruption) — both fatal to analytics and to agents acting on the data.

## Approach (SPEC §6)
1. **Deterministic keys first.** Verified email, corporate domain, external CRM IDs — exact, high-precision matches.
2. **Probabilistic matching for the rest.** Score candidate pairs on name/company/geo agreement using the Fellegi–Sunter framework; cluster above a threshold. Reference tools: [Splink](https://moj-analytical-services.github.io/splink/), [Zingg](https://www.zingg.ai/), [Dedupe](https://github.com/dedupeio/dedupe). The reference implementation ships a deliberately crude stand-in (`resolve.py`) to show the shape, not to be used in production.
3. **Thresholds, not guesses.** Above `auto_merge` → merge; between `review` and `auto_merge` → queue for a human; below → distinct. Never auto-merge on a weak score.
4. **Reversible merge/split.** Merges and splits are recorded as L0 events (`inferred` or `human`), so a wrong merge is undone by superseding the event — history intact. A stable `entity_id` (independent of file path) is what makes this possible.

## Why identity is separate from the file path
OKF, brain.md, and Basic Memory all key identity to a *file path* or a *single
namespace*. That is fine for notes; it is wrong for CRM, where the same entity is
asserted by many sources under many keys and must survive renames and merges. Entity.md
keeps a stable `profile.id` and treats the path as a human-friendly alias.

## Lint support
The health check flags the same email appearing on two entities (a likely missed
merge) and near-duplicate names — cheap signals that resolution needs attention. Real
deployments should run resolution continuously, not just at ingest.
