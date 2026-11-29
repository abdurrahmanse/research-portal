import uuid
from collections.abc import Iterable, Sequence

from sqlalchemy import Select, select

from app.modules.academic_structure.models import AcademicSession, Department, Program
from app.shared.db import get_or_404
from app.shared.repository import BaseRepository


def program_ids_of_department(department_id: uuid.UUID) -> Select[uuid.UUID]:
    """A subquery other modules may embed in their own queries."""
    return select(Program.id).where(Program.department_id == department_id)


class AcademicRepository(BaseRepository):
    async def departments(self) -> Sequence[Department]:
        query = select(Department).order_by(Department.name)
        return (await self.db.scalars(query)).all()

    async def programs(self) -> Sequence[Program]:
        return (await self.db.scalars(select(Program).order_by(Program.code))).all()

    async def sessions(self) -> Sequence[AcademicSession]:
        query = select(AcademicSession).order_by(AcademicSession.starts_on.desc())
        return (await self.db.scalars(query)).all()

    async def department(self, department_id: uuid.UUID) -> Department:
        return await get_or_404(self.db, Department, department_id)

    async def program(self, program_id: uuid.UUID) -> Program:
        return await get_or_404(self.db, Program, program_id)

    async def departments_by_id(
        self, ids: Iterable[uuid.UUID]
    ) -> dict[uuid.UUID, Department]:
        query = select(Department).where(Department.id.in_(set(ids)))
        return {row.id: row for row in await self.db.scalars(query)}

    async def programs_by_id(
        self, ids: Iterable[uuid.UUID]
    ) -> dict[uuid.UUID, Program]:
        query = select(Program).where(Program.id.in_(set(ids)))
        return {row.id: row for row in await self.db.scalars(query)}

    async def sessions_by_id(
        self, ids: Iterable[uuid.UUID]
    ) -> dict[uuid.UUID, AcademicSession]:
        query = select(AcademicSession).where(AcademicSession.id.in_(set(ids)))
        return {row.id: row for row in await self.db.scalars(query)}
