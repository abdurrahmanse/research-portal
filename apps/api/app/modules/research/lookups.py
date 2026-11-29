"""Project reads and the one status change other modules may ask for."""

import uuid
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from typing import Any

from sqlalchemy import Select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.academic_structure import public as academic
from app.modules.authentication.public import Principal
from app.modules.research import policy, repository
from app.modules.research.models import ResearchProject
from app.modules.research.repository import ResearchRepository
from app.modules.students import public as students


@dataclass(frozen=True, slots=True)
class Brief:
    id: uuid.UUID
    code: str
    title: str
    status: str


def _brief(row: ResearchProject) -> Brief:
    return Brief(row.id, row.code, row.title, row.status)


async def briefs(db: AsyncSession, ids: Iterable[uuid.UUID]) -> dict[uuid.UUID, Brief]:
    return {r.id: _brief(r) for r in await ResearchRepository(db).by_ids(ids)}


async def projects_of_student(
    db: AsyncSession, student_id: uuid.UUID
) -> Select[uuid.UUID]:
    return repository.project_ids_with_enrollments(
        students.enrollment_ids_of(student_id)
    )


async def search(
    db: AsyncSession, user: Principal, term: str, limit: int
) -> list[Brief]:
    scope = await policy.visible_ids(db, user)
    return [_brief(r) for r in await ResearchRepository(db).search(scope, term, limit)]


async def statistics(db: AsyncSession, user: Principal) -> dict[str, dict[str, int]]:
    """Counts of visible projects by status and by starting year."""
    scope = await policy.visible_ids(db, user)
    year = func.to_char(ResearchProject.started_on, "YYYY")
    result: dict[str, dict[str, int]] = {}
    for name, column in (("status", ResearchProject.status), ("year", year)):
        counts = await ResearchRepository(db).count_by(column, scope)
        result[name] = {str(key): count for key, count in counts.items()}
    return result


async def counts_by_department_and_program(
    db: AsyncSession, user: Principal
) -> tuple[dict[str, int], dict[str, int]]:
    scope = await policy.visible_ids(db, user)
    repo = ResearchRepository(db)
    by_department = await repo.count_by(ResearchProject.department_id, scope)
    by_program = await repo.count_by(ResearchProject.program_id, scope)
    departments = await academic.department_names(db, by_department)
    programs = await academic.programs_by_id(db, by_program)
    return (
        {
            departments[key]: total
            for key, total in sorted(
                by_department.items(), key=lambda item: departments[item[0]]
            )
        },
        {
            programs[key].code: total
            for key, total in sorted(
                by_program.items(), key=lambda item: programs[item[0]].code
            )
        },
    )


async def active_ids(db: AsyncSession, user: Principal) -> Select[uuid.UUID]:
    scope = await policy.visible_ids(db, user)
    return scope.where(ResearchProject.status == "ACTIVE")


async def scoped_page(
    db: AsyncSession,
    user: Principal,
    model: Any,
    *,
    project_id: uuid.UUID | None,
    student_id: uuid.UUID | None,
    cursor: str | None,
    limit: int,
    where: Iterable[Any] = (),
) -> tuple[list[Any], str | None, dict[uuid.UUID, Brief]]:
    """A page of any table with `project_id`, limited to visible projects."""
    rows, next_cursor = await ResearchRepository(db).record_page(
        model,
        await policy.visible_ids(db, user),
        project_id=project_id,
        of_student=(await projects_of_student(db, student_id) if student_id else None),
        cursor=cursor,
        limit=limit,
        where=where,
    )
    return rows, next_cursor, await briefs(db, [r.project_id for r in rows])


async def enrollment_ids_of_project(
    db: AsyncSession, project_id: uuid.UUID
) -> list[uuid.UUID]:
    return await ResearchRepository(db).enrollment_ids(project_id)


async def mark_completed(db: AsyncSession, project_id: uuid.UUID) -> None:
    project = await ResearchRepository(db).get(project_id)
    project.status = "COMPLETED"
    project.completed_on = date.today()
