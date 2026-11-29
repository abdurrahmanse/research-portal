import uuid
from datetime import date
from typing import Literal

from pydantic import Field

from app.shared.records import ProjectRecordOut
from app.shared.schemas import Input, Output


class RosterEntry(Output):
    name: str
    role: str


class DecisionOut(ProjectRecordOut):
    stage_name: str
    attempt: int
    committee: str | None
    outcome: str
    comment: str
    resolution_no: str | None
    decided_by: str
    recorded_by: str
    decided_on: date
    roster: list[RosterEntry]


class DecisionIn(Input):
    project_id: uuid.UUID
    stage_id: uuid.UUID
    committee_id: uuid.UUID | None = None
    outcome: Literal["APPROVED", "CONDITIONAL", "REVISION_REQUIRED", "REJECTED"]
    comment: str = Field(min_length=5, max_length=4000)
    resolution_no: str | None = Field(default=None, max_length=60)
    decided_by: str = Field(min_length=2, max_length=160)


class PendingOut(Output):
    project_id: uuid.UUID
    project_code: str
    project_title: str
    stage_id: uuid.UUID
    stage_name: str
    attempt: int
