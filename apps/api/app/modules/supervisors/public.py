"""What other modules may use."""

import uuid
from collections.abc import Iterable, Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.supervisors.assignments import end_active, new_assignment
from app.modules.supervisors.models import SupervisionAssignment
from app.modules.supervisors.repository import SupervisionRepository, project_ids_of


async def history(
    db: AsyncSession, project_ids: Iterable[uuid.UUID]
) -> Sequence[SupervisionAssignment]:
    return await SupervisionRepository(db).history(project_ids)


async def is_active_supervisor(
    db: AsyncSession, project_id: uuid.UUID, faculty_id: uuid.UUID
) -> bool:
    return await SupervisionRepository(db).is_active(project_id, faculty_id)


async def supervises(
    db: AsyncSession, project_id: uuid.UUID, faculty_id: uuid.UUID
) -> bool:
    """Currently supervisor or co-supervisor."""
    return await is_active_supervisor(db, project_id, faculty_id)


async def workload(db: AsyncSession) -> dict[uuid.UUID, int]:
    return await SupervisionRepository(db).active_counts()


__all__ = [
    "end_active",
    "history",
    "is_active_supervisor",
    "new_assignment",
    "project_ids_of",
    "supervises",
    "workload",
]
