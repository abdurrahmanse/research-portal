"""Research records and the record-level access policy.

Account permissions come from the central policy. Here they are combined with
scope: department for coordinators, and supervision or committee mandate for
faculty. Every project-related module must use these functions.
"""

import uuid
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from typing import Any

from sqlalchemy import ColumnElement, Select, false, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authentication.public import Permission, Principal
from app.modules.committees import public as committees
from app.modules.faculty import public as faculty
from app.modules.research.models import (
    PROJECT_STATUSES,
    ProjectStudent,
    ResearchProject,
)
from app.modules.students import public as students
from app.modules.supervisors import public as supervisors
from app.shared.db import forbidden, get_or_404, paginate


@dataclass(frozen=True, slots=True)
class Brief:
    id: uuid.UUID
    code: str
    title: str
    status: str


async def visible_ids(db: AsyncSession, user: Principal) -> Select[uuid.UUID]:
    """A SELECT of the project ids this user may see."""
    query = select(ResearchProject.id)
    if Permission.RESEARCH_VIEW_ALL in user.permissions:
        return query
    profile = await faculty.profile_for_user(db, user.id)
    if profile is None:
        return query.where(false())
    scopes: list[ColumnElement[bool]] = [
        ResearchProject.id.in_(supervisors.project_ids_of(profile.id)),
        ResearchProject.id.in_(committees.mandated_project_ids(profile.id)),
    ]
    if Permission.RESEARCH_VIEW_DEPARTMENT in user.permissions:
        scopes.append(ResearchProject.department_id == profile.department_id)
    return query.where(or_(*scopes))


async def require_view(
    db: AsyncSession, user: Principal, project_id: uuid.UUID
) -> ResearchProject:
    scope = await visible_ids(db, user)
    project = await db.scalar(
        select(ResearchProject).where(
            ResearchProject.id == project_id, ResearchProject.id.in_(scope)
        )
    )
    if project is None:
        # The same answer for hidden and missing records.
        await get_or_404(db, ResearchProject, uuid.UUID(int=0))
    assert project is not None  # noqa: S101  # get_or_404 raised otherwise
    return project


async def manages_department(
    db: AsyncSession, user: Principal, department_id: uuid.UUID
) -> bool:
    if Permission.RESEARCH_MANAGE not in user.permissions:
        return False
    if Permission.RESEARCH_VIEW_ALL in user.permissions:
        return True
    profile = await faculty.profile_for_user(db, user.id)
    return profile is not None and profile.department_id == department_id


async def manages_scope(
    db: AsyncSession, user: Principal, department_id: uuid.UUID | None
) -> bool:
    """University-wide records need university-wide authority."""
    if department_id is None:
        return Permission.RESEARCH_VIEW_ALL in user.permissions
    return Permission.RESEARCH_VIEW_ALL in user.permissions or await manages_department(
        db, user, department_id
    )


async def require_manage(
    db: AsyncSession, user: Principal, project_id: uuid.UUID
) -> ResearchProject:
    project = await require_view(db, user, project_id)
    if not await manages_department(db, user, project.department_id):
        raise forbidden()
    return project


async def can_edit(db: AsyncSession, user: Principal, project: ResearchProject) -> bool:
    """Managers of the department, and current supervisors of the project."""
    if await manages_department(db, user, project.department_id):
        return True
    profile = await faculty.profile_for_user(db, user.id)
    return profile is not None and await supervisors.is_active_supervisor(
        db, project.id, profile.id
    )


async def require_edit(
    db: AsyncSession, user: Principal, project_id: uuid.UUID
) -> ResearchProject:
    project = await require_view(db, user, project_id)
    if not await can_edit(db, user, project):
        raise forbidden()
    return project


async def briefs(db: AsyncSession, ids: Iterable[uuid.UUID]) -> dict[uuid.UUID, Brief]:
    rows = await db.scalars(
        select(ResearchProject).where(ResearchProject.id.in_(set(ids)))
    )
    return {r.id: Brief(r.id, r.code, r.title, r.status) for r in rows}


async def projects_of_student(
    db: AsyncSession, student_id: uuid.UUID
) -> Select[uuid.UUID]:
    return select(ProjectStudent.project_id).where(
        ProjectStudent.enrollment_id.in_(students.enrollment_ids_of(student_id))
    )


async def visible_enrollment_ids(
    db: AsyncSession, user: Principal
) -> Select[uuid.UUID]:
    return select(ProjectStudent.enrollment_id).where(
        ProjectStudent.project_id.in_(await visible_ids(db, user))
    )


async def search(
    db: AsyncSession, user: Principal, term: str, limit: int
) -> list[Brief]:
    rows = await db.scalars(
        select(ResearchProject)
        .where(
            ResearchProject.id.in_(await visible_ids(db, user)),
            or_(
                ResearchProject.title.icontains(term, autoescape=True),
                ResearchProject.code.icontains(term, autoescape=True),
                ResearchProject.abstract.icontains(term, autoescape=True),
            ),
        )
        .order_by(ResearchProject.code)
        .limit(limit)
    )
    return [Brief(r.id, r.code, r.title, r.status) for r in rows]


async def statistics(db: AsyncSession, user: Principal) -> dict[str, dict[str, int]]:
    """Counts of visible projects by status and by starting year."""
    scope = await visible_ids(db, user)
    result: dict[str, dict[str, int]] = {}
    year = func.to_char(ResearchProject.started_on, "YYYY")
    for name, column in (("status", ResearchProject.status), ("year", year)):
        rows = await db.execute(
            select(column, func.count())
            .where(ResearchProject.id.in_(scope))
            .group_by(column)
            .order_by(column)
        )
        result[name] = {str(key): count for key, count in rows}
    return result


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
    query = select(model).where(
        model.project_id.in_(await visible_ids(db, user)), *where
    )
    if project_id:
        query = query.where(model.project_id == project_id)
    if student_id:
        query = query.where(
            model.project_id.in_(await projects_of_student(db, student_id))
        )
    rows, next_cursor = await paginate(db, query, model, cursor, limit)
    return rows, next_cursor, await briefs(db, [r.project_id for r in rows])


async def enrollment_ids_of_project(
    db: AsyncSession, project_id: uuid.UUID
) -> list[uuid.UUID]:
    rows = await db.scalars(
        select(ProjectStudent.enrollment_id).where(
            ProjectStudent.project_id == project_id
        )
    )
    return list(rows)


async def mark_completed(db: AsyncSession, project_id: uuid.UUID) -> None:
    project = await get_or_404(db, ResearchProject, project_id)
    project.status = "COMPLETED"
    project.completed_on = date.today()


__all__ = [
    "PROJECT_STATUSES",
    "Brief",
    "Filters",
    "briefs",
    "can_edit",
    "enrollment_ids_of_project",
    "manages_department",
    "manages_scope",
    "mark_completed",
    "present",
    "projects_of_student",
    "require_edit",
    "require_manage",
    "require_view",
    "scoped_page",
    "search",
    "statistics",
    "visible_enrollment_ids",
    "visible_ids",
]


from app.modules.research.records import Filters, present  # noqa: E402
