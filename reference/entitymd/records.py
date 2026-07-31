"""L0 — the raw, append-only, bitemporal event log.

An Event is one immutable assertion about one attribute of one entity. Events
are never edited; corrections are new events that ``supersedes`` prior ones.
See SPEC.md §4.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Iterator

RAW_DIRNAME = "_raw"
EVENTS_FILENAME = "events.ndjson"

_FIELDS = (
    "event_id", "entity_id", "attribute", "value", "source", "assertion_type",
    "valid_from", "recorded_at", "valid_to", "confidence", "supersedes",
    "source_ref", "subject_key_id",
)


@dataclass
class Event:
    event_id: str
    entity_id: str
    attribute: str
    value: Any
    source: str
    assertion_type: str          # observed | inferred | human
    valid_from: str              # valid time (ISO-8601)
    recorded_at: str             # transaction time (ISO-8601)
    valid_to: str | None = None
    confidence: float | None = None
    supersedes: list[str] = field(default_factory=list)
    source_ref: str | None = None
    subject_key_id: str | None = None

    @classmethod
    def from_dict(cls, d: dict) -> "Event":
        kwargs = {k: d.get(k) for k in _FIELDS if k in d}
        kwargs.setdefault("supersedes", [])
        return cls(**kwargs)

    def to_dict(self) -> dict:
        out = {}
        for k in _FIELDS:
            v = getattr(self, k)
            if v is None or (k == "supersedes" and not v):
                continue
            out[k] = v
        return out


def entity_raw_dir(bundle: str, slug: str) -> str:
    return os.path.join(bundle, RAW_DIRNAME, slug)


def load_entity_events(bundle: str, slug: str) -> list[Event]:
    """Load one entity's event log (the directory name is a human slug)."""
    path = os.path.join(entity_raw_dir(bundle, slug), EVENTS_FILENAME)
    return _read_ndjson(path)


def load_all_events(bundle: str) -> dict[str, list[Event]]:
    """Return {slug: [Event, ...]} for every entity under _raw/."""
    raw = os.path.join(bundle, RAW_DIRNAME)
    out: dict[str, list[Event]] = {}
    if not os.path.isdir(raw):
        return out
    for slug in sorted(os.listdir(raw)):
        d = os.path.join(raw, slug)
        if not os.path.isdir(d):
            continue
        events = _read_ndjson(os.path.join(d, EVENTS_FILENAME))
        if events:
            out[slug] = events
    return out


def append_event(bundle: str, slug: str, event: Event) -> None:
    """Append one event. This is the ONLY way to change what a profile says."""
    d = entity_raw_dir(bundle, slug)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, EVENTS_FILENAME), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(event.to_dict(), ensure_ascii=False) + "\n")


def _read_ndjson(path: str) -> list[Event]:
    if not os.path.exists(path):
        return []
    events: list[Event] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            events.append(Event.from_dict(json.loads(line)))
    return events


def active_events(events: list[Event]) -> list[Event]:
    """Drop events that a later event ``supersedes``."""
    superseded: set[str] = set()
    for e in events:
        superseded.update(e.supersedes or [])
    return [e for e in events if e.event_id not in superseded]
