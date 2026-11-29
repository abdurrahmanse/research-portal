"""What other modules may use."""

import uuid
from collections.abc import Iterable

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.academic_structure.models import LEVELS, Program
from app.modules.academic_structure.repository import (
    AcademicRepository,
    program_ids_of_department,
)


async def department_names(
    db: AsyncSession, ids: Iterable[uuid.UUID]
) -> dict[uuid.UUID, str]:
    rows = await AcademicRepository(db).departments_by_id(ids)
    return {key: row.name for key, row in rows.items()}


async def programs_by_id(
    db: AsyncSession, ids: Iterable[uuid.UUID]
) -> dict[uuid.UUID, Program]:
    return await AcademicRepository(db).programs_by_id(ids)


async def session_names(
    db: AsyncSession, ids: Iterable[uuid.UUID]
) -> dict[uuid.UUID, str]:
    rows = await AcademicRepository(db).sessions_by_id(ids)
    return {key: row.name for key, row in rows.items()}


async def require_program(db: AsyncSession, program_id: uuid.UUID) -> Program:
    return await AcademicRepository(db).program(program_id)


async def require_department(db: AsyncSession, department_id: uuid.UUID) -> None:
    await AcademicRepository(db).department(department_id)


__all__ = [
    "LEVELS",
    "department_names",
    "program_ids_of_department",
    "programs_by_id",
    "require_department",
    "require_program",
    "session_names",
]
