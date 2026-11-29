import uuid
from collections.abc import Iterable

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.academic_structure.models import (
    LEVELS,
    AcademicSession,
    Department,
    Program,
)
from app.shared.db import get_or_404


async def department_names(
    db: AsyncSession, ids: Iterable[uuid.UUID]
) -> dict[uuid.UUID, str]:
    rows = await db.scalars(select(Department).where(Department.id.in_(set(ids))))
    return {row.id: row.name for row in rows}


async def programs_by_id(
    db: AsyncSession, ids: Iterable[uuid.UUID]
) -> dict[uuid.UUID, Program]:
    rows = await db.scalars(select(Program).where(Program.id.in_(set(ids))))
    return {row.id: row for row in rows}


async def session_names(
    db: AsyncSession, ids: Iterable[uuid.UUID]
) -> dict[uuid.UUID, str]:
    rows = await db.scalars(
        select(AcademicSession).where(AcademicSession.id.in_(set(ids)))
    )
    return {row.id: row.name for row in rows}


def program_ids_of_department(department_id: uuid.UUID) -> Select[uuid.UUID]:
    return select(Program.id).where(Program.department_id == department_id)


async def require_program(db: AsyncSession, program_id: uuid.UUID) -> Program:
    return await get_or_404(db, Program, program_id)


async def require_department(db: AsyncSession, department_id: uuid.UUID) -> None:
    await get_or_404(db, Department, department_id)


__all__ = [
    "LEVELS",
    "department_names",
    "program_ids_of_department",
    "programs_by_id",
    "require_department",
    "require_program",
    "session_names",
]
