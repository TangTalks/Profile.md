# Contributing

Entity.md is an open spec + reference implementation. Contributions to both are
welcome — especially critiques of the design (see the review in `docs/`).

## Ways to contribute
- **Spec feedback / RFCs.** Open an issue proposing a change to [`SPEC.md`](SPEC.md).
  Explain the problem, the proposal, and OKF-compatibility impact. Breaking changes
  need a migration note.
- **Reference implementation.** Keep it small, dependency-light, and readable — it is
  a teaching implementation, not a product. Core stays stdlib + PyYAML; heavier bits
  (DuckDB, embeddings) go behind optional extras.
- **Examples.** Additional worked bundles that exercise resolution, survivorship
  conflicts, or graph queries are valuable.

## Ground rules for changes
- **Reproducibility is sacred.** Any change must keep the invariant that profiles
  rebuild byte-stable from `_raw/` (`entitymd lint` must stay green).
- **Profiles are projections.** Never add a path that treats a hand-edited `.md` as
  source of truth.
- **Conform to OKF.** New frontmatter goes under `profile:`; new edge syntax must
  remain valid Markdown.

## Dev setup
```bash
cd reference
pip install -e '.[dev]'
pytest
entitymd materialize ../examples && entitymd lint ../examples
```

## PR checklist
- [ ] `pytest` passes and `entitymd lint ../examples` is green
- [ ] Spec/docs updated if behavior changed
- [ ] No new required dependency in the core package without discussion

By contributing you agree your contributions are licensed under [Apache-2.0](LICENSE).
See [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
