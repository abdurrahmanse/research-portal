"""Read-only shapes handed to other modules."""

import uuid
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Stage:
    id: uuid.UUID
    project_id: uuid.UUID
    position: int
    name: str
    stage_type: str
    required_document: str | None
    status: str
    attempt: int


@dataclass(frozen=True, slots=True)
class Event:
    project_id: uuid.UUID
    kind: str
    message: str
    actor_name: str
    occurred_at: datetime
