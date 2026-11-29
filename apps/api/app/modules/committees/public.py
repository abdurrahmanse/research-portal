"""What other modules may use."""

import uuid
from collections.abc import Iterable

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.committees.membership import assign_to_project, roster
from app.modules.committees.repository import CommitteeRepository, mandated_project_ids


async def chaired_for(
    db: AsyncSession, faculty_id: uuid.UUID, project_id: uuid.UUID
) -> list[uuid.UUID]:
    """Committees this teacher chairs that have a mandate over the project."""
    return await CommitteeRepository(db).chaired_for(faculty_id, project_id)


async def committee_names(
    db: AsyncSession, ids: Iterable[uuid.UUID | None]
) -> dict[uuid.UUID, str]:
    wanted = [i for i in ids if i]
    rows = await CommitteeRepository(db).by_ids(wanted)
    return {key: row.name for key, row in rows.items()}


async def of_project(db: AsyncSession, project_id: uuid.UUID) -> list[uuid.UUID]:
    return await CommitteeRepository(db).of_project(project_id)


__all__ = [
    "assign_to_project",
    "chaired_for",
    "committee_names",
    "mandated_project_ids",
    "of_project",
    "roster",
]
