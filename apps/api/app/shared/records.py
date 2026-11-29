"""Fields every list of project records shows."""

import uuid

from pydantic import BaseModel


class ProjectRecordOut(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    project_code: str
    project_title: str
