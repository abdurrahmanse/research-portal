import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import Field

from app.shared.schemas import Input, Output


class StudentRef(Output):
    id: uuid.UUID
    name: str
    student_no: str


class SupervisorRef(Output):
    faculty_id: uuid.UUID
    name: str
    role: str
    started_on: date
    ended_on: date | None


class StageOut(Output):
    id: uuid.UUID
    position: int
    name: str
    stage_type: str
    required_document: str | None
    status: str
    attempt: int


class EventOut(Output):
    kind: str
    message: str
    actor_name: str
    occurred_at: datetime


class ProjectRow(Output):
    id: uuid.UUID
    code: str
    title: str
    status: str
    source: str
    verified: bool
    level: str
    program: str
    department: str
    students: list[StudentRef]
    supervisor: str | None
    current_stage: str | None
    current_stage_status: str | None
    stages_total: int
    stages_approved: int
    started_on: date
    completed_on: date | None


class ProjectDetail(ProjectRow):
    abstract: str
    supervision: list[SupervisorRef]
    stages: list[StageOut]
    timeline: list[EventOut]
    can_edit: bool
    can_manage: bool
    # Computed by the same policy that guards recording a decision.
    can_decide: bool
    decides_for_department: bool
    decision_committees: list[uuid.UUID]


class ProjectIn(Input):
    title: str = Field(min_length=8, max_length=300)
    abstract: str = Field(default="", max_length=4000)
    program_id: uuid.UUID
    enrollment_ids: list[uuid.UUID] = Field(min_length=1, max_length=6)
    supervisor_id: uuid.UUID


class SupervisorIn(Input):
    faculty_id: uuid.UUID
    role: Literal["SUPERVISOR", "CO_SUPERVISOR"]


class ReopenIn(Input):
    reason: str = Field(min_length=5, max_length=500)


class ProjectStatusIn(Input):
    status: Literal["ACTIVE", "ON_HOLD", "DISCONTINUED"]
    reason: str = Field(min_length=5, max_length=500)
