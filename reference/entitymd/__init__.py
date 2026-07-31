"""Entity.md reference implementation.

A deliberately small, dependency-light demonstration of the Entity.md spine:

    raw event log (L0)  ->  resolve (L1)  ->  materialize profile (L2)
                                              ->  graph (L3)  ->  analytics (L4)

The point is to prove the *invariants* (SPEC.md §3), not to be a product:
profiles are pure projections of an append-only, bitemporal event log, produced
by declarative survivorship rules, and reproducible byte-for-byte from L0.
"""

__version__ = "0.1.0"

from .records import Event, load_entity_events, load_all_events  # noqa: F401
from .materialize import materialize_entity, materialize_bundle  # noqa: F401
