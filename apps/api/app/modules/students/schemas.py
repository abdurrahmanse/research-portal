import uuid

from pydantic import Field

from app.shared.schemas import Input, Output


class EnrollmentOut(Output):
    id: uuid.UUID
    student_no: str
    program_id: uuid.UUID
    program: str
    level: str
    session: str
    status: str


class StudentOut(Output):
    id: uuid.UUID
    name: str
    email: str | None
    phone: str | None
    enrollments: list[EnrollmentOut]


class StudentIn(Input):
    name: str = Field(min_length=2, max_length=120)
    email: str | None = Field(default=None, max_length=320)
    phone: str | None = Field(default=None, max_length=32)
    student_no: str = Field(min_length=3, max_length=32, pattern=r"^[A-Za-z0-9-]+$")
    program_id: uuid.UUID
    session_id: uuid.UUID
