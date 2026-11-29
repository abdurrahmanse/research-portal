import uuid
from datetime import date
from typing import Literal

from pydantic import Field

from app.shared.records import ProjectRecordOut
from app.shared.schemas import Input

Status = Literal[
    "DRAFT", "SUBMITTED", "UNDER_REVIEW", "ACCEPTED", "PUBLISHED", "REJECTED"
]


class PublicationOut(ProjectRecordOut):
    title: str
    authors: str
    venue: str
    venue_type: str
    status: str
    doi: str | None
    published_on: date | None


class PublicationIn(Input):
    project_id: uuid.UUID
    title: str = Field(min_length=8, max_length=300)
    authors: str = Field(min_length=2, max_length=500)
    venue: str = Field(min_length=2, max_length=200)
    venue_type: Literal["JOURNAL", "CONFERENCE"]
    status: Status = "DRAFT"
    doi: str | None = Field(default=None, max_length=120)
    published_on: date | None = None


class PublicationStatusIn(Input):
    status: Status
    published_on: date | None = None
