# Security & privacy

This is the layer most likely to be fatal in enterprise use, and the one an immutable
log of personal data makes *harder*, not easier. Treat it as a first-class design
constraint, not an afterthought.

## Immutability vs. the right to erasure
GDPR/CCPA give data subjects the right to **erasure** and **rectification**. An
append-only log of PII collides with this directly — you cannot simply delete a row
without breaking the log's integrity and your provenance guarantees.

**Solution: crypto-shredding.** Encrypt each subject's PII payloads with a per-subject
key; to honor an erasure request, **delete the key**. The ciphertext remains in the
log (structure and provenance chain intact) but is unrecoverable — a cryptographic
tombstone. Rectification stays a normal superseding event. `record.schema.json`
reserves `subject_key_id` for this.

## Access control git does not provide
Git is all-or-nothing per file: no row/field-level ACLs, no encryption-at-rest story,
no redaction primitive. A folder of plaintext customer PII synced to laptops is a
breach surface and a compliance problem the moment you leave single-user local use.
Implement:
- **Field-level classification** (PII / sensitive / public) in the ontology, and
  **redaction in the projection** so lower-trust readers/agents get a masked profile.
- **Per-tenant / per-record access** enforced by the serving layer, not the filesystem.
- **Encryption at rest** for `_raw/` and any exported analytics artifact.

## Agents writing back
When agents *write* to records, provenance stops being a nicety and becomes a control:
every agent write is an event with `assertion_type: inferred` and a named `source`
(`llm:<model>`), so you can audit, attribute, and roll back machine-made changes. Gate
high-impact writes (deleting data, sending outreach) behind human approval.

## PII minimization & retention
Don't ingest fields you don't need; set retention on raw sources; keep the analytics
projection to the columns analytics actually uses. The legibility that makes Entity.md
pleasant also makes over-collection more visible — use that.

## Threat-model note
The trust surface (a readable profile with citations) is also an **exfiltration-value**
surface: one file can concentrate everything known about a person. Access control and
encryption matter *more* here than in a normalized DB, precisely because the artifact
is so consumable.
