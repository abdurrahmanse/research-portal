import uuid
from datetime import datetime
from typing import Literal

from pydantic import AwareDatetime, Field

from app.shared.records import ProjectRecordOut
from app.shared.schemas import Input


class PresentationOut(ProjectRecordOut):
    committee: str | None
    kind: str
    scheduled_at: datetime
    venue: str
    status: str
    remarks: str


class PresentationIn(Input):
    project_id: uuid.UUID
    committee_id: uuid.UUID | None = None
    kind: Literal["PROPOSAL", "PROGRESS", "PRE_DEFENSE", "FINAL_DEFENSE"]
    scheduled_at: AwareDatetime
    venue: str = Field(min_length=2, max_length=120)


class ResultIn(Input):
    status: Literal["COMPLETED", "CANCELLED"]
    remarks: str = Field(min_length=3, max_length=4000)
