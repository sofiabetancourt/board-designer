"""Keeps each visitor's work in memory. Everything is lost on restart."""

from dataclasses import dataclass, field
from uuid import uuid4

from style_spec import StyleSpec


@dataclass
class Session:
    id: str
    images: list[bytes]  # shrunk JPEGs
    style_spec: StyleSpec | None = None  # filled in by the analyze step
    versions: list = field(default_factory=list)  # Phase 3
    messages: list = field(default_factory=list)  # Phase 3


_sessions: dict[str, Session] = {}


def create(images: list[bytes]) -> Session:
    # A random ID, so nobody can guess someone else's session.
    session = Session(id=uuid4().hex, images=images)
    _sessions[session.id] = session
    return session


def get(session_id: str) -> Session | None:
    return _sessions.get(session_id)
