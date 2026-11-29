import uuid

from pydantic import Field

from app.modules.authentication.public import Email
from app.shared.schemas import Input


class FacultyOut(Input):
    id: uuid.UUID
    name: str
    email: str
    designation: str
    department_id: uuid.UUID
    department: str
    is_external: bool


class FacultyIn(Input):
    name: str = Field(min_length=2, max_length=120)
    email: Email
    designation: str = Field(min_length=2, max_length=80)
    department_id: uuid.UUID
    is_external: bool = False
