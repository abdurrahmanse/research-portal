import uuid
from datetime import date
from typing import Literal

from pydantic import Field

from app.shared.schemas import Input, Output


class MemberOut(Output):
    faculty_id: uuid.UUID
    name: str
    role: str
    started_on: date
    ended_on: date | None


class CommitteeOut(Output):
    id: uuid.UUID
    name: str
    kind: str
    department: str | None
    members: list[MemberOut]
    project_count: int


class CommitteeIn(Input):
    name: str = Field(min_length=3, max_length=160)
    kind: str = Field(min_length=2, max_length=40)
    department_id: uuid.UUID | None = None


class MemberIn(Input):
    faculty_id: uuid.UUID
    role: Literal["CHAIR", "MEMBER"] = "MEMBER"


class MandateIn(Input):
    project_id: uuid.UUID
