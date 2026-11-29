import uuid
from datetime import datetime

from app.shared.schemas import Output


class Activity(Output):
    project_id: uuid.UUID
    project_code: str
    message: str
    actor_name: str
    occurred_at: datetime


class Upcoming(Output):
    project_id: uuid.UUID
    project_code: str
    kind: str
    scheduled_at: datetime
    venue: str


class Pending(Output):
    project_id: uuid.UUID
    project_code: str
    stage_name: str


class Dashboard(Output):
    projects_total: int
    students_total: int
    publications_published: int
    by_status: dict[str, int]
    by_year: dict[str, int]
    by_department: dict[str, int]
    by_program: dict[str, int]
    # Active research only.
    by_stage: dict[str, int]
    pending: list[Pending]
    upcoming: list[Upcoming]
    activity: list[Activity]
