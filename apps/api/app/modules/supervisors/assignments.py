"""Starting and ending assignments. The caller commits."""

import uuid
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.supervisors.models import SupervisionAssignment
from app.modules.supervisors.repository import SupervisionRepository


def new_assignment(
    project_id: uuid.UUID, faculty_id: uuid.UUID, role: str, started_on: date
) -> SupervisionAssignment:
    return SupervisionAssignment(
        project_id=project_id,
        faculty_id=faculty_id,
        role=role,
        started_on=started_on,
    )


async def end_active(db: AsyncSession, project_id: uuid.UUID, role: str) -> None:
    for row in await SupervisionRepository(db).active_in_role(project_id, role):
        row.ended_on = date.today()
    await db.flush()
