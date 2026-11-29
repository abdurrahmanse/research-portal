import uuid
from datetime import date

from pydantic import Field

from app.shared.records import ProjectRecordOut
from app.shared.schemas import Input


class ReportOut(ProjectRecordOut):
    period: str
    summary: str
    percent: int
    feedback: str
    submitted_on: date


class ReportIn(Input):
    project_id: uuid.UUID
    period: str = Field(min_length=3, max_length=60)
    summary: str = Field(min_length=10, max_length=6000)
    percent: int = Field(ge=0, le=100)
    feedback: str = Field(default="", max_length=4000)
