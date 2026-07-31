"""L1 — identity resolution (demonstration).

Deterministic keys first (verified email, domain, external id); then a crude
similarity score with thresholds standing in for a probabilistic matcher
(Fellegi–Sunter / Splink / Zingg). Real deployments MUST use reversible
merge/split recorded as L0 events. See SPEC.md §6 and docs/entity-resolution.md.
"""
from __future__ import annotations

from difflib import SequenceMatcher

from .records import Event, active_events


def _norm(s) -> str:
    return "".join(ch.lower() for ch in str(s) if ch.isalnum())


def deterministic_key(events: list[Event]):
    for e in events:
        if e.attribute == "email" and e.assertion_type in ("observed", "human"):
            return ("email", _norm(e.value))
    for e in events:
        if e.attribute == "domain":
            return ("domain", _norm(e.value))
    for e in events:
        if e.attribute.startswith("external_id"):
            return ("external_id", _norm(e.value))
    return None


def _attr(events, name):
    vals = [e.value for e in events if e.attribute == name]
    return vals[0] if vals else None


def similarity(a: list[Event], b: list[Event]) -> float:
    """Toy scorer: name similarity, boosted by matching company/domain."""
    na, nb = _attr(a, "title") or _attr(a, "slug"), _attr(b, "title") or _attr(b, "slug")
    name = SequenceMatcher(None, _norm(_attr(a, "name") or na), _norm(_attr(b, "name") or nb)).ratio()
    ca, cb = _attr(a, "rel.works_at") or _attr(a, "domain"), _attr(b, "rel.works_at") or _attr(b, "domain")
    company = 1.0 if ca and ca == cb else 0.0
    return round(0.7 * name + 0.3 * company, 3)


def resolve(all_events: dict[str, list[Event]], ontology: dict) -> dict:
    """Cluster slugs into entities. Returns clusters + a human-review queue."""
    cfg = (ontology or {}).get("resolution", {})
    auto = cfg.get("auto_merge_threshold", 0.92)
    review = cfg.get("review_threshold", 0.70)

    events = {slug: active_events(evs) for slug, evs in all_events.items()}

    # Deterministic pass: group by shared key.
    key_to_slugs: dict = {}
    keyless = []
    for slug, evs in events.items():
        k = deterministic_key(evs)
        (key_to_slugs.setdefault(k, []).append(slug) if k else keyless.append(slug))

    clusters = [slugs for slugs in key_to_slugs.values()]
    # Probabilistic pass over keyless entities: suggest merges for review.
    review_queue = []
    for i, s1 in enumerate(keyless):
        placed = False
        for cl in clusters:
            score = max((similarity(events[s1], events[s2]) for s2 in cl), default=0.0)
            if score >= auto:
                cl.append(s1)
                placed = True
                break
            if score >= review:
                review_queue.append({"candidate": s1, "cluster": cl, "score": score})
        if not placed:
            clusters.append([s1])

    return {
        "clusters": clusters,
        "review_queue": review_queue,
        "thresholds": {"auto_merge": auto, "review": review},
    }
