"""Helpers for reading a materialized bundle (L2 files on disk)."""
from __future__ import annotations

import glob
import os
import re

import yaml

PROFILE_DIRS = ["people", "organizations", "opportunities", "industries", "addresses"]

_TYPED_EDGE = re.compile(r"^-\s+([a-z0-9_]+)\s+\[\[([^\]]+)\]\]", re.MULTILINE)
_BARE_LINK = re.compile(r"\[\[([^\]]+)\]\]")


def parse_md(path: str):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            return yaml.safe_load(parts[1]) or {}, parts[2].lstrip("\n")
    return {}, text


def iter_profiles(bundle: str):
    """Yield (path, frontmatter, body) for every profile file."""
    for d in PROFILE_DIRS:
        for path in sorted(glob.glob(os.path.join(bundle, d, "*.md"))):
            fm, body = parse_md(path)
            yield path, fm, body


def concept_id(bundle: str, path: str) -> str:
    rel = os.path.relpath(path, bundle)
    return rel[:-3] if rel.endswith(".md") else rel


def extract_edges(body: str):
    """Return (typed_edges, bare_targets) from a profile body."""
    typed = _TYPED_EDGE.findall(body)                       # [(edge_type, target)]
    typed_targets = {t for _, t in typed}
    bare = [t for t in _BARE_LINK.findall(body) if t not in typed_targets]
    return typed, bare
