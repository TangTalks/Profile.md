"""L2 — materialize a profile as a *pure projection* of the event log.

Every displayed attribute value is chosen by the declarative survivorship policy
in schema/ontology.seed.yaml (SPEC.md §5). The rendered .md is reproducible from
L0 + policy: no field depends on wall-clock time, so `materialize` is idempotent
and lint can detect drift by re-projecting and diffing.
"""
from __future__ import annotations

import os
from typing import Any

import yaml

from .records import Event, active_events, load_all_events

# Attributes that are structural rather than displayed key facts.
_META_ATTRS = {"type", "slug", "title", "name", "status", "synthesis"}


# --------------------------------------------------------------------------- #
# Ontology / survivorship
# --------------------------------------------------------------------------- #
def load_ontology(bundle: str) -> dict:
    """Ontology lives in the bundle, else falls back to the repo's schema/."""
    for path in (
        os.path.join(bundle, "schema", "ontology.seed.yaml"),
        os.path.join(bundle, "ontology.seed.yaml"),
        os.path.join(os.path.dirname(__file__), "..", "..", "schema", "ontology.seed.yaml"),
    ):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                return yaml.safe_load(fh)
    return {"entity_types": {}, "edge_types": {}, "survivorship": {"default": {"strategy": "most_recent_valid"}}}


def _matches(ev: Event, cond: dict) -> bool:
    for k, v in cond.items():
        actual = getattr(ev, k, None)
        if isinstance(v, list):
            if actual not in v:
                return False
        elif actual != v:
            return False
    return True


def _rank_key(strategy: str):
    if strategy == "highest_confidence":
        return lambda e: (e.confidence or 0.0, e.recorded_at or "")
    if strategy == "most_recent_recorded":
        return lambda e: (e.recorded_at or "", e.confidence or 0.0)
    # default: most_recent_valid
    return lambda e: (e.valid_from or "", e.confidence or 0.0)


def select_value(attribute: str, events: list[Event], policy: dict):
    """Return (winning Event, rule_description) or (None, None)."""
    cands = [e for e in events if e.attribute == attribute]
    if not cands:
        return None, None

    default = policy.get("default", {"strategy": "most_recent_valid", "tie_breaker": "highest_confidence"})
    spec = policy.get("attributes", {}).get(attribute)

    rules = []
    if isinstance(spec, list):
        rules = spec
    elif isinstance(spec, dict):
        rules = [spec]

    for rule in rules:
        pool = cands
        if "require" in rule:
            pool = [e for e in pool if _matches(e, rule["require"])]
        if "prefer" in rule:
            preferred = [e for e in pool if _matches(e, rule["prefer"])]
            pool = preferred or ([] if _hard_prefer(rule) else pool)
        if not pool:
            continue
        strategy = rule.get("strategy", default.get("strategy", "most_recent_valid"))
        winner = max(pool, key=_rank_key(strategy))
        return winner, _describe(rule, strategy)

    # fall through to default
    pool = cands
    strategy = default.get("strategy", "most_recent_valid")
    winner = max(pool, key=_rank_key(strategy))
    return winner, f"default: {strategy}"


def _hard_prefer(rule: dict) -> bool:
    # A `prefer` with no strategy acts as a hard filter (e.g. human override wins
    # outright); a `prefer` + `strategy` is a soft preference within a pool.
    return "strategy" not in rule


def _describe(rule: dict, strategy: str) -> str:
    bits = []
    if "prefer" in rule:
        bits.append("prefer " + ", ".join(f"{k}={v}" for k, v in rule["prefer"].items()))
    if "require" in rule:
        bits.append("require " + ", ".join(f"{k}={v}" for k, v in rule["require"].items()))
    bits.append(strategy)
    return "rule: " + "; ".join(bits)


# --------------------------------------------------------------------------- #
# Projection
# --------------------------------------------------------------------------- #
def _first(events, attribute, policy):
    ev, why = select_value(attribute, events, policy)
    return (ev.value if ev else None), ev, why


def materialize_entity(bundle: str, slug: str, events: list[Event], ontology: dict) -> tuple[str, str]:
    """Return (output_relpath, file_contents) for one entity."""
    events = active_events(events)
    policy = ontology.get("survivorship", {})
    etypes = ontology.get("entity_types", {})

    etype = _first(events, "type", policy)[0] or "Concept"
    slug_val = _first(events, "slug", policy)[0] or slug
    title = _first(events, "name", policy)[0] or _first(events, "title", policy)[0] or slug_val
    status = _first(events, "status", policy)[0] or "established"

    directory = etypes.get(etype, {}).get("dir", etype.lower())
    relpath = f"{directory}/{slug_val}.md"

    # Displayed scalar attributes (everything that isn't meta or a relationship).
    attr_names = sorted({
        e.attribute for e in events
        if e.attribute not in _META_ATTRS and not e.attribute.startswith("rel.")
    })
    attributes: dict[str, Any] = {}
    emails, aliases, confidences = [], [], []
    for name in attr_names:
        ev, why = select_value(name, events, policy)
        if not ev:
            continue
        attributes[name] = _prov(ev, why)
        if ev.confidence is not None:
            confidences.append(ev.confidence)
        if name == "email":
            emails = _unique([e.value for e in events if e.attribute == "email"])
        if name == "alias":
            aliases = _unique([e.value for e in events if e.attribute == "alias"])

    identity = {}
    if emails:
        identity["emails"] = emails
    if aliases:
        identity["aliases"] = aliases

    fm = {
        "type": etype,
        "title": title,
        "profile": {
            "id": events[0].entity_id if events else slug_val,
            **({"identity": identity} if identity else {}),
            "status": status,
            "confidence": round(sum(confidences) / len(confidences), 3) if confidences else None,
            "sources": _unique([e.source for e in events]),
            "attributes": {k: v for k, v in attributes.items()},
            "updated_at": max((e.recorded_at for e in events), default=""),
            "spec": ontology.get("spec", "0.1"),
        },
    }
    fm["profile"] = {k: v for k, v in fm["profile"].items() if v not in (None, {}, [])}

    body = _render_body(title, events, attributes, etype, etypes, policy)
    front = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True).rstrip()
    return relpath, f"---\n{front}\n---\n\n{body}\n"


def _prov(ev: Event, why: str) -> dict:
    out = {"value": ev.value, "source": ev.source, "assertion_type": ev.assertion_type}
    if ev.valid_from:
        out["valid_from"] = ev.valid_from
    if ev.recorded_at:
        out["recorded_at"] = ev.recorded_at
    if ev.confidence is not None:
        out["confidence"] = ev.confidence
    out["selected_by"] = why
    return out


def _render_body(title, events, attributes, etype, etypes, policy) -> str:
    lines = [f"# {title}", ""]

    syn_ev, _ = select_value("synthesis", events, policy)
    if syn_ev:
        lines += [str(syn_ev.value), ""]

    # Key facts (ontology-declared key attributes for this type).
    key_attrs = etypes.get(etype, {}).get("key_attributes", list(attributes.keys()))
    rows = [(a, attributes[a]) for a in key_attrs if a in attributes]
    if rows:
        lines += ["## Key facts", "", "| Field | Value | Source |", "|---|---|---|"]
        for a, prov in rows:
            lines.append(f"| {a} | {prov['value']} | {prov['source']} |")
        lines.append("")

    # Relationships -> typed wikilinks (OKF-legible, graph-parseable).
    rels = _current_relationships(events)
    if rels:
        lines += ["## Relationships", ""]
        for edge_type, target in rels:
            lines.append(f"- {edge_type} [[{target}]]")
        lines.append("")

    # Timeline -> human digest of L0 (newest first).
    tl = [e for e in events if e.attribute not in {"slug", "type", "synthesis"}]
    tl.sort(key=lambda e: e.recorded_at or "", reverse=True)
    if tl:
        lines += ["## Timeline", ""]
        for e in tl[:12]:
            day = (e.recorded_at or "")[:10]
            val = f"[[{e.value}]]" if e.attribute.startswith("rel.") else e.value
            lines.append(f"- [{day}] {e.source}: {e.attribute} = {val}")
        lines.append("")

    return "\n".join(lines).rstrip()


def _current_relationships(events) -> list[tuple[str, str]]:
    seen, out = set(), []
    for e in sorted(events, key=lambda e: e.recorded_at or ""):
        if not e.attribute.startswith("rel."):
            continue
        edge_type = e.attribute[4:]
        key = (edge_type, e.value)
        if e.value and key not in seen:
            seen.add(key)
            out.append((edge_type, e.value))
    return out


def _unique(seq):
    out = []
    for x in seq:
        if x not in out:
            out.append(x)
    return out


def materialize_bundle(bundle: str, write: bool = True) -> dict[str, str]:
    """Materialize every entity. Returns {relpath: contents}. Pure function of L0."""
    ontology = load_ontology(bundle)
    all_events = load_all_events(bundle)
    out: dict[str, str] = {}
    for slug, events in all_events.items():
        relpath, contents = materialize_entity(bundle, slug, events, ontology)
        out[relpath] = contents
        if write:
            dest = os.path.join(bundle, relpath)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "w", encoding="utf-8") as fh:
                fh.write(contents)
    return out
