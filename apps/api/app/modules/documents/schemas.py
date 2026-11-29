import uuid
from datetime import datetime
from typing import Literal

from app.shared.records import ProjectRecordOut
from app.shared.schemas import Output

Kind = Literal[
    "PROPOSAL",
    "PRESENTATION",
    "PROGRESS_REPORT",
    "THESIS",
    "SIMILARITY_REPORT",
    "PAPER",
    "MINUTES",
    "OTHER",
]


class VersionOut(Output):
    id: uuid.UUID
    version_no: int
    file_name: str
    size_bytes: int
    uploaded_by: str
    created_at: datetime


class DocumentOut(ProjectRecordOut):
    kind: str
    title: str
    versions: list[VersionOut]
