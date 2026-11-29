import uuid
from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.faculty.models import FacultyProfile
from app.shared.db import get_or_404


async def profile_for_user(
    db: AsyncSession, user_id: uuid.UUID
) -> FacultyProfile | None:
    return await db.scalar(
        select(FacultyProfile).where(FacultyProfile.user_id == user_id)
    )


async def faculty_names(
    db: AsyncSession, ids: Iterable[uuid.UUID]
) -> dict[uuid.UUID, str]:
    rows = await db.scalars(
        select(FacultyProfile).where(FacultyProfile.id.in_(set(ids)))
    )
    return {row.id: row.name for row in rows}


async def require_faculty(db: AsyncSession, faculty_id: uuid.UUID) -> FacultyProfile:
    return await get_or_404(db, FacultyProfile, faculty_id)


__all__ = ["faculty_names", "profile_for_user", "require_faculty"]
