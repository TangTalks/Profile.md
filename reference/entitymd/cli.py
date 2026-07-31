"""Entity.md reference CLI.

    entitymd materialize <bundle>     rebuild every profile from the raw log (L0 -> L2)
    entitymd lint <bundle>            health check (drift, schema, ontology, orphans)
    entitymd graph <bundle> [-o f]    build the typed entity graph (L3)
    entitymd analytics <bundle> [-o]  project the columnar analytics table (L4)
    entitymd resolve <bundle>         show identity clusters + review queue (L1)
"""
from __future__ import annotations

import argparse
import json
import sys

from .analytics import project
from .graph import build_graph
from .lint import format_report, lint
from .materialize import load_ontology, materialize_bundle
from .records import load_all_events
from .resolve import resolve


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="entitymd", description="Entity.md reference implementation")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("materialize", "lint", "graph", "analytics", "resolve"):
        sp = sub.add_parser(name)
        sp.add_argument("bundle", help="path to a Entity.md bundle")
        if name in ("graph", "analytics"):
            sp.add_argument("-o", "--out", default=None, help="output file")
    args = p.parse_args(argv)

    if args.cmd == "materialize":
        out = materialize_bundle(args.bundle, write=True)
        print(f"materialized {len(out)} profiles from the raw log:")
        for rel in sorted(out):
            print(f"  {rel}")
        return 0

    if args.cmd == "lint":
        report = lint(args.bundle)
        print(format_report(report))
        return 1 if report["status"] == "red" else 0

    if args.cmd == "graph":
        g = build_graph(args.bundle)
        _emit(g, args.out)
        print(f"nodes={len(g['nodes'])} edges={len(g['edges'])} "
              f"orphans={len(g['orphans'])} violations={len(g['ontology_violations'])}")
        return 0

    if args.cmd == "analytics":
        res = project(args.bundle, args.out)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "resolve":
        res = resolve(load_all_events(args.bundle), load_ontology(args.bundle))
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    return 2


def _emit(obj, out):
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    sys.exit(main())
