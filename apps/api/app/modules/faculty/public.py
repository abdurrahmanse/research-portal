"""What other modules may use."""

import uuid
from collections.abc import Iterable

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.faculty.models import FacultyProfile
from app.modules.faculty.repository import FacultyRepository


async def profile_for_user(
    db: AsyncSession, user_id: uuid.UUID
) -> FacultyProfile | None:
    return await FacultyRepository(db).for_user(user_id)


async def faculty_names(
    db: AsyncSession, ids: Iterable[uuid.UUID]
) -> dict[uuid.UUID, str]:
    rows = await FacultyRepository(db).by_ids(ids)
    return {key: row.name for key, row in rows.items()}


async def require_faculty(db: AsyncSession, faculty_id: uuid.UUID) -> FacultyProfile:
    return await FacultyRepository(db).get(faculty_id)


__all__ = ["faculty_names", "profile_for_user", "require_faculty"]
