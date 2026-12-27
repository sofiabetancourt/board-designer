"""Keeps each visitor's work in memory. Everything is lost on restart."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from style_spec import StyleSpec


@dataclass
class Version:
    number: int
    html: str
    prompt: str  # the request or feedback that produced it
    created: datetime


@dataclass
class Session:
    id: str
    images: list[bytes]  # shrunk JPEGs
    style_spec: StyleSpec | None = None  # filled in by the analyze step
    versions: list[Version] = field(default_factory=list)
    messages: list = field(default_factory=list)  # Phase 3


_sessions: dict[str, Session] = {}


def create(images: list[bytes]) -> Session:
    # A random ID, so nobody can guess someone else's session.
    session = Session(id=uuid4().hex, images=images)
    _sessions[session.id] = session
    return session


def get(session_id: str) -> Session | None:
    return _sessions.get(session_id)


def add_version(session: Session, html: str, prompt: str) -> Version:
    version = Version(
        number=len(session.versions) + 1,
        html=html,
        prompt=prompt,
        created=datetime.now(timezone.utc),
    )
    session.versions.append(version)
    return version
