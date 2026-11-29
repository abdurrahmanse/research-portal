"""Membership and mandate rules that other modules also need."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.committees.models import ProjectCommittee
from app.modules.committees.repository import CommitteeRepository
from app.modules.faculty import public as faculty


async def roster(db: AsyncSession, committee_id: uuid.UUID) -> list[dict[str, str]]:
    """The current membership, for storing with a decision."""
    rows = await CommitteeRepository(db).current_members(committee_id)
    names = await faculty.faculty_names(db, [r.faculty_id for r in rows])
    return sorted(
        ({"name": names[r.faculty_id], "role": r.role} for r in rows),
        key=lambda member: (member["role"] != "CHAIR", member["name"]),
    )


async def assign_to_project(
    db: AsyncSession, project_id: uuid.UUID, committee_id: uuid.UUID
) -> None:
    """Gives a committee a mandate over a project, once. The caller commits."""
    repo = CommitteeRepository(db)
    await repo.get(committee_id)
    if committee_id not in await repo.of_project(project_id):
        db.add(ProjectCommittee(project_id=project_id, committee_id=committee_id))
