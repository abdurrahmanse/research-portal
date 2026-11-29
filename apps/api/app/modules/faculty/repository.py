import uuid
from collections.abc import Iterable

from sqlalchemy import or_, select

from app.modules.faculty.models import FacultyProfile
from app.shared.db import get_or_404, paginate
from app.shared.repository import BaseRepository


class FacultyRepository(BaseRepository):
    async def page(
        self, term: str | None, cursor: str | None, limit: int
    ) -> tuple[list[FacultyProfile], str | None]:
        query = select(FacultyProfile)
        if term:
            query = query.where(
                or_(
                    FacultyProfile.name.icontains(term, autoescape=True),
                    FacultyProfile.email.icontains(term, autoescape=True),
                )
            )
        return await paginate(self.db, query, FacultyProfile, cursor, limit)

    async def get(self, faculty_id: uuid.UUID) -> FacultyProfile:
        return await get_or_404(self.db, FacultyProfile, faculty_id)

    async def for_user(self, user_id: uuid.UUID) -> FacultyProfile | None:
        query = select(FacultyProfile).where(FacultyProfile.user_id == user_id)
        return await self.db.scalar(query)

    async def by_ids(self, ids: Iterable[uuid.UUID]) -> dict[uuid.UUID, FacultyProfile]:
        query = select(FacultyProfile).where(FacultyProfile.id.in_(set(ids)))
        return {row.id: row for row in await self.db.scalars(query)}
