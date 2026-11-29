import uuid
from collections.abc import Iterable, Sequence
from datetime import date

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.supervisors.models import SupervisionAssignment


def project_ids_of(faculty_id: uuid.UUID) -> Select[uuid.UUID]:
    """Projects the teacher supervises now or supervised before."""
    return select(SupervisionAssignment.project_id).where(
        SupervisionAssignment.faculty_id == faculty_id
    )


async def history(
    db: AsyncSession, project_ids: Iterable[uuid.UUID]
) -> Sequence[SupervisionAssignment]:
    query = (
        select(SupervisionAssignment)
        .where(SupervisionAssignment.project_id.in_(set(project_ids)))
        .order_by(SupervisionAssignment.started_on, SupervisionAssignment.role.desc())
    )
    return (await db.scalars(query)).all()


async def is_active_supervisor(
    db: AsyncSession, project_id: uuid.UUID, faculty_id: uuid.UUID
) -> bool:
    return bool(
        await db.scalar(
            select(SupervisionAssignment.id).where(
                SupervisionAssignment.project_id == project_id,
                SupervisionAssignment.faculty_id == faculty_id,
                SupervisionAssignment.ended_on.is_(None),
            )
        )
    )


async def supervises(
    db: AsyncSession, project_id: uuid.UUID, faculty_id: uuid.UUID
) -> bool:
    """Currently supervisor or co-supervisor."""
    return await is_active_supervisor(db, project_id, faculty_id)


async def workload(db: AsyncSession) -> dict[uuid.UUID, int]:
    rows = await db.execute(
        select(SupervisionAssignment.faculty_id, func.count())
        .where(SupervisionAssignment.ended_on.is_(None))
        .group_by(SupervisionAssignment.faculty_id)
    )
    return {faculty_id: count for faculty_id, count in rows}


def new_assignment(
    project_id: uuid.UUID, faculty_id: uuid.UUID, role: str, started_on: date
) -> SupervisionAssignment:
    return SupervisionAssignment(
        project_id=project_id,
        faculty_id=faculty_id,
        role=role,
        started_on=started_on,
    )


async def end_active(db: AsyncSession, project_id: uuid.UUID, role: str) -> None:
    rows = await db.scalars(
        select(SupervisionAssignment).where(
            SupervisionAssignment.project_id == project_id,
            SupervisionAssignment.role == role,
            SupervisionAssignment.ended_on.is_(None),
        )
    )
    for row in rows:
        row.ended_on = date.today()
    await db.flush()


__all__ = [
    "end_active",
    "history",
    "is_active_supervisor",
    "new_assignment",
    "project_ids_of",
    "workload",
]
