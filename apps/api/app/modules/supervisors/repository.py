import uuid
from collections.abc import Iterable, Sequence

from sqlalchemy import Select, func, select

from app.modules.supervisors.models import SupervisionAssignment
from app.shared.repository import BaseRepository


def project_ids_of(faculty_id: uuid.UUID) -> Select[uuid.UUID]:
    """Projects the teacher supervises now or supervised before."""
    return select(SupervisionAssignment.project_id).where(
        SupervisionAssignment.faculty_id == faculty_id
    )


class SupervisionRepository(BaseRepository):
    async def history(
        self, project_ids: Iterable[uuid.UUID]
    ) -> Sequence[SupervisionAssignment]:
        query = (
            select(SupervisionAssignment)
            .where(SupervisionAssignment.project_id.in_(set(project_ids)))
            .order_by(
                SupervisionAssignment.started_on, SupervisionAssignment.role.desc()
            )
        )
        return (await self.db.scalars(query)).all()

    async def is_active(self, project_id: uuid.UUID, faculty_id: uuid.UUID) -> bool:
        query = select(SupervisionAssignment.id).where(
            SupervisionAssignment.project_id == project_id,
            SupervisionAssignment.faculty_id == faculty_id,
            SupervisionAssignment.ended_on.is_(None),
        )
        return bool(await self.db.scalar(query))

    async def active_in_role(
        self, project_id: uuid.UUID, role: str
    ) -> Sequence[SupervisionAssignment]:
        query = select(SupervisionAssignment).where(
            SupervisionAssignment.project_id == project_id,
            SupervisionAssignment.role == role,
            SupervisionAssignment.ended_on.is_(None),
        )
        return (await self.db.scalars(query)).all()

    async def active_counts(self) -> dict[uuid.UUID, int]:
        rows = await self.db.execute(
            select(SupervisionAssignment.faculty_id, func.count())
            .where(SupervisionAssignment.ended_on.is_(None))
            .group_by(SupervisionAssignment.faculty_id)
        )
        return {faculty_id: count for faculty_id, count in rows}
