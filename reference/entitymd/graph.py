"""L3 — build the typed entity graph from materialized profiles.

Edges come from the OKF-legible typed wikilinks in profile bodies
(`- edge_type [[target]]`). Edge types are validated against the governed
ontology in Strict mode. See SPEC.md §8 and docs/ontology-and-graph.md.
"""
from __future__ import annotations

from .bundle import concept_id, extract_edges, iter_profiles
from .materialize import load_ontology


def build_graph(bundle: str) -> dict:
    ontology = load_ontology(bundle)
    allowed = set((ontology.get("edge_types") or {}).keys())
    mode = ontology.get("mode", "strict")

    nodes: dict[str, dict] = {}
    edges: list[dict] = []
    inbound: dict[str, int] = {}
    violations: list[dict] = []

    for path, fm, body in iter_profiles(bundle):
        cid = concept_id(bundle, path)
        nodes[cid] = {"type": fm.get("type"), "title": fm.get("title")}
        typed, bare = extract_edges(body)
        for edge_type, target in typed:
            edges.append({"src": cid, "edge_type": edge_type, "dst": target, "derived_from": "in_file_link"})
            inbound[target] = inbound.get(target, 0) + 1
            if mode == "strict" and edge_type not in allowed:
                violations.append({"src": cid, "edge_type": edge_type, "dst": target})
        for target in bare:
            edges.append({"src": cid, "edge_type": "relates_to", "dst": target, "derived_from": "in_file_link"})
            inbound[target] = inbound.get(target, 0) + 1

    orphans = sorted(cid for cid in nodes if inbound.get(cid, 0) == 0)
    return {
        "nodes": nodes,
        "edges": edges,
        "orphans": orphans,
        "ontology_violations": violations,
        "mode": mode,
    }
