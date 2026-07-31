"""Health check / lint (SPEC.md §11, CLAUDE.md). Drift is the #1 production
failure mode, so this is not optional. Flags problems; never deletes.
"""
from __future__ import annotations

import os

from .bundle import iter_profiles
from .graph import build_graph
from .materialize import load_ontology, materialize_bundle

REQUIRED_FM = ["type", ("profile", "id"), ("profile", "status")]


def _get(fm, key):
    if isinstance(key, tuple):
        cur = fm
        for k in key:
            cur = (cur or {}).get(k) if isinstance(cur, dict) else None
        return cur
    return fm.get(key)


def lint(bundle: str) -> dict:
    ontology = load_ontology(bundle)
    entity_types = set((ontology.get("entity_types") or {}).keys())
    report = {"errors": [], "warnings": [], "info": []}

    # 1. Schema integrity + ontology conformance.
    seen_emails: dict[str, str] = {}
    for path, fm, _ in iter_profiles(bundle):
        rel = os.path.relpath(path, bundle)
        for key in REQUIRED_FM:
            if _get(fm, key) in (None, ""):
                report["errors"].append(f"{rel}: missing required frontmatter {key}")
        etype = fm.get("type")
        if entity_types and etype not in entity_types and ontology.get("mode") == "strict":
            report["errors"].append(f"{rel}: type '{etype}' not in strict ontology")
        # duplicate-email (possible missed merge)
        for em in ((fm.get("profile") or {}).get("identity", {}) or {}).get("emails", []) or []:
            if em in seen_emails and seen_emails[em] != rel:
                report["warnings"].append(f"duplicate email {em}: {seen_emails[em]} & {rel} (missed merge?)")
            seen_emails[em] = rel

    # 2. Reproducibility drift (Invariant P1): does re-projection match disk?
    projected = materialize_bundle(bundle, write=False)
    for relpath, expected in projected.items():
        disk_path = os.path.join(bundle, relpath)
        if not os.path.exists(disk_path):
            report["errors"].append(f"{relpath}: projected from L0 but missing on disk (run materialize)")
            continue
        with open(disk_path, encoding="utf-8") as fh:
            actual = fh.read()
        if _strip_updated(actual) != _strip_updated(expected):
            report["errors"].append(f"{relpath}: DRIFT — on-disk profile differs from L0 projection")

    # 3. Graph health: ontology violations + orphans.
    g = build_graph(bundle)
    for v in g["ontology_violations"]:
        report["errors"].append(f"{v['src']}: edge type '{v['edge_type']}' not in ontology")
    for o in g["orphans"]:
        report["info"].append(f"orphan (no inbound edges): {o}")

    status = "red" if report["errors"] else ("yellow" if report["warnings"] else "green")
    report["status"] = status
    return report


def _strip_updated(text: str) -> str:
    return "\n".join(l for l in text.splitlines() if "updated_at" not in l)


def format_report(report: dict) -> str:
    icon = {"green": "🟢", "yellow": "🟡", "red": "🔴"}.get(report["status"], "")
    out = [f"# Lint report — {icon} {report['status'].upper()}", ""]
    for level in ("errors", "warnings", "info"):
        items = report.get(level, [])
        if items:
            out.append(f"## {level.title()} ({len(items)})")
            out += [f"- {x}" for x in items]
            out.append("")
    return "\n".join(out).rstrip()
