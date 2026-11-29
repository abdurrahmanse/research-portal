import uuid
from datetime import date
from typing import Literal

from pydantic import Field

from app.shared.records import ProjectRecordOut
from app.shared.schemas import Input, Output


class IssuedOut(ProjectRecordOut):
    student_id: uuid.UUID
    student_name: str
    kind: str
    serial_no: str
    verify_code: str
    status: str
    issued_by: str
    issued_on: date
    revoked_reason: str | None


class IssueIn(Input):
    project_id: uuid.UUID
    student_id: uuid.UUID
    kind: Literal[
        "COMPLETION_CERTIFICATE",
        "ENROLLMENT_LETTER",
        "SUPERVISOR_APPLICATION",
        "EXTENSION_APPLICATION",
    ]


class RevokeIn(Input):
    reason: str = Field(min_length=5, max_length=500)


class VerificationOut(Output):
    """Only what the blueprint allows a stranger to see."""

    valid: bool
    kind: str
    serial_no: str
    student: str
    program: str
    title: str
    issued_on: date
