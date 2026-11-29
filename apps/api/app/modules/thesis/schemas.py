import uuid
from datetime import date
from typing import Literal

from pydantic import Field

from app.shared.records import ProjectRecordOut
from app.shared.schemas import Input


class ThesisOut(ProjectRecordOut):
    title: str
    status: str
    similarity_percent: int | None
    submitted_on: date | None
    defense_on: date | None
    completed_on: date | None


class ThesisIn(Input):
    project_id: uuid.UUID
    title: str = Field(min_length=8, max_length=300)
    status: Literal["DRAFT", "SUBMITTED", "UNDER_EXAMINATION", "CORRECTIONS", "PASSED"]
    similarity_percent: int | None = Field(default=None, ge=0, le=100)
    defense_on: date | None = None
