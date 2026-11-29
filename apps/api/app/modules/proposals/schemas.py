import uuid
from datetime import date

from pydantic import Field

from app.shared.records import ProjectRecordOut
from app.shared.schemas import Input


class ProposalOut(ProjectRecordOut):
    revision: int
    title: str
    summary: str
    status: str
    submitted_on: date


class ProposalIn(Input):
    project_id: uuid.UUID
    title: str = Field(min_length=8, max_length=300)
    summary: str = Field(min_length=20, max_length=6000)
