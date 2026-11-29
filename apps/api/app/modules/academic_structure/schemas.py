import uuid
from datetime import date
from typing import Literal

from pydantic import Field

from app.shared.schemas import Input, Output


class DepartmentOut(Output):
    id: uuid.UUID
    code: str
    name: str


class ProgramOut(Output):
    id: uuid.UUID
    department_id: uuid.UUID
    code: str
    name: str
    level: str


class SessionOut(Output):
    id: uuid.UUID
    name: str
    starts_on: date
    ends_on: date


class Structure(Output):
    departments: list[DepartmentOut]
    programs: list[ProgramOut]
    sessions: list[SessionOut]


class DepartmentIn(Input):
    code: str = Field(min_length=2, max_length=16)
    name: str = Field(min_length=3, max_length=160)


class ProgramIn(Input):
    department_id: uuid.UUID
    code: str = Field(min_length=2, max_length=24)
    name: str = Field(min_length=3, max_length=160)
    level: Literal["BACHELOR", "MASTER", "MPHIL", "PHD"]
