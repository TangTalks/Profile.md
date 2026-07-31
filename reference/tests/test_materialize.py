"""Tests for the survivorship projection and core invariants."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from entitymd.materialize import load_ontology, materialize_bundle, select_value  # noqa: E402
from entitymd.records import Event, active_events, load_all_events  # noqa: E402

BUNDLE = os.path.join(os.path.dirname(__file__), "..", "..", "examples")


def _ev(**kw):
    base = dict(event_id="e", entity_id="x", attribute="job_title", value="v",
                source="s", assertion_type="observed", valid_from="2026-01-01",
                recorded_at="2026-01-01")
    base.update(kw)
    return Event.from_dict(base)


def test_human_override_beats_vendor():
    ont = load_ontology(BUNDLE)
    events = [
        _ev(event_id="1", source="clearbit", value="Director", valid_from="2026-05-01", confidence=0.8),
        _ev(event_id="2", source="human:sam", assertion_type="human", value="VP", valid_from="2026-01-01"),
    ]
    ev, why = select_value("job_title", events, ont["survivorship"])
    assert ev.value == "VP"            # human override wins outright
    assert "human" in why


def test_email_requires_observed_not_inferred():
    ont = load_ontology(BUNDLE)
    events = [
        _ev(attribute="email", event_id="1", assertion_type="inferred", value="guess@acme.com", confidence=0.99),
        _ev(attribute="email", event_id="2", assertion_type="observed", value="real@acme.com", valid_from="2026-02-01"),
    ]
    ev, _ = select_value("email", events, ont["survivorship"])
    assert ev.value == "real@acme.com"   # inferred email is never selected


def test_supersedes_drops_corrected_event():
    events = [_ev(event_id="1", value="old"), _ev(event_id="2", value="new", supersedes=["1"])]
    active = active_events(events)
    assert [e.value for e in active] == ["new"]


def test_bundle_is_reproducible():
    """Materializing twice yields identical output (Invariant P1)."""
    first = materialize_bundle(BUNDLE, write=False)
    second = materialize_bundle(BUNDLE, write=False)
    assert first == second
    assert first, "examples bundle should produce at least one profile"
