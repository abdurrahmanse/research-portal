import uuid

from app.shared.schemas import Output


class StudentHit(Output):
    student_id: uuid.UUID
    name: str
    student_no: str


class ProjectHit(Output):
    id: uuid.UUID
    code: str
    title: str
    status: str


class Results(Output):
    students: list[StudentHit]
    projects: list[ProjectHit]
