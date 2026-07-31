# Entity.md — reference implementation

A small, dependency-light demonstration of the Entity.md spine. It is a
teaching implementation of [`../SPEC.md`](../SPEC.md), not a product.

```
records.py      L0  append-only, bitemporal event log
resolve.py      L1  identity resolution (deterministic + toy probabilistic)
materialize.py  L2  survivorship projection -> the profile .md (pure function of L0)
graph.py        L3  typed edges from OKF-legible wikilinks
analytics.py    L4  columnar projection (DuckDB/Parquet, else JSON)
lint.py             health check incl. reproducibility-drift detection
cli.py              `entitymd` entry point
```

## Install & run

```bash
python -m pip install -e .                 # core (PyYAML only)
python -m pip install -e '.[analytics]'    # + DuckDB for real Parquet output

entitymd materialize ../examples          # rebuild all profiles from ../examples/_raw
entitymd lint ../examples                 # 🟢/🟡/🔴 health report
entitymd graph ../examples -o /tmp/graph.json
entitymd analytics ../examples -o /tmp/gold.parquet
entitymd resolve ../examples
```

## The invariant to notice

Delete every generated profile and rebuild — the files come back identical:

```bash
rm ../examples/people/*.md ../examples/organizations/*.md ../examples/opportunities/*.md
entitymd materialize ../examples          # regenerates them, byte-stable
entitymd lint ../examples                 # green: no drift
```

That reproducibility (SPEC Invariant P1) is the whole point: the profile is a
*projection* of the immutable log, never a hand-edited source of truth.

## Tests

```bash
pip install pytest && pytest
```
