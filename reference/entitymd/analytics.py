"""L4 — project profiles into a compacted columnar table for analytics.

Analytics NEVER scans per-entity files at query time (SPEC.md §9). This module
flattens every profile into one row and writes a single columnar artifact
(Parquet via DuckDB when available; JSON otherwise) plus a couple of example
aggregate metrics.
"""
from __future__ import annotations

import json
import os

from .bundle import iter_profiles


def build_rows(bundle: str) -> list[dict]:
    rows = []
    for path, fm, _ in iter_profiles(bundle):
        prof = fm.get("profile", {}) or {}
        attrs = prof.get("attributes", {}) or {}
        row = {
            "id": prof.get("id"),
            "type": fm.get("type"),
            "title": fm.get("title"),
            "status": prof.get("status"),
            "confidence": prof.get("confidence"),
            "sources": ",".join(prof.get("sources", []) or []),
        }
        for name, prov in attrs.items():
            row[name] = prov.get("value") if isinstance(prov, dict) else prov
        rows.append(row)
    return rows


def _metrics(rows: list[dict]) -> dict:
    pipeline: dict[str, float] = {}
    industries: dict[str, int] = {}
    for r in rows:
        if r.get("type") == "Opportunity" and r.get("amount") is not None:
            try:
                pipeline[r.get("stage", "?")] = pipeline.get(r.get("stage", "?"), 0.0) + float(r["amount"])
            except (TypeError, ValueError):
                pass
        if r.get("type") == "Organization" and r.get("industry"):
            industries[r["industry"]] = industries.get(r["industry"], 0) + 1
    return {"pipeline_amount_by_stage": pipeline, "orgs_by_industry": industries}


def project(bundle: str, out_path: str | None) -> dict:
    rows = build_rows(bundle)
    out_path = out_path or os.path.join(bundle, "_analytics", "gold.parquet")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    engine = "json"
    try:
        import duckdb  # type: ignore

        con = duckdb.connect()
        con.execute("CREATE TABLE gold AS SELECT * FROM read_json_auto(?)", [_dump_tmp(rows, out_path)])
        con.execute(f"COPY gold TO '{out_path}' (FORMAT PARQUET)")
        engine = "duckdb/parquet"
    except Exception:
        out_path = out_path.replace(".parquet", ".json")
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, indent=2, ensure_ascii=False)

    return {"rows": len(rows), "engine": engine, "out": out_path, "metrics": _metrics(rows)}


def _dump_tmp(rows, out_path) -> str:
    tmp = out_path + ".rows.json"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False)
    return tmp
