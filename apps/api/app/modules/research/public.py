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

from app.modules.academic_structure import public as academic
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


@dataclass(frozen=True, slots=True)
class DecisionAuthority:
    """Who may decide on a project's stages."""

    # May decide for the department, with or without naming a committee.
    departmental: bool
    # Committees the user chairs that have a mandate over this project.
    committees: tuple[uuid.UUID, ...]
    # The user supervises this project and so may not decide on it.
    conflicted: bool

    @property
    def can_decide(self) -> bool:
        return not self.conflicted and (self.departmental or bool(self.committees))


async def is_supervised_by(
    db: AsyncSession, user: Principal, project_id: uuid.UUID
) -> bool:
    """Whether the user currently supervises or co-supervises the project."""
    profile = await faculty.profile_for_user(db, user.id)
    return profile is not None and await supervisors.supervises(
        db, project_id, profile.id
    )


async def decision_authority(
    db: AsyncSession, user: Principal, project: ResearchProject
) -> DecisionAuthority:
    """No role, including Super Admin, overrides the conflict of interest."""
    departmental = (
        Permission.DECISIONS_RECORD in user.permissions
        and await manages_department(db, user, project.department_id)
    )
    profile = await faculty.profile_for_user(db, user.id)
    if profile is None:
        return DecisionAuthority(departmental, (), False)
    return DecisionAuthority(
        departmental,
        tuple(await committees.chaired_for(db, profile.id, project.id)),
        await supervisors.supervises(db, project.id, profile.id),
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


async def visible_student_ids(
    db: AsyncSession, user: Principal
) -> Select[uuid.UUID] | None:
    """Student records this user may see. None means every student.

    Includes students in visible research and, for coordinators, everyone
    enrolled in their department's programs.
    """
    if Permission.RESEARCH_VIEW_ALL in user.permissions:
        return None
    programs = None
    profile = await faculty.profile_for_user(db, user.id)
    if profile and Permission.RESEARCH_VIEW_DEPARTMENT in user.permissions:
        programs = academic.program_ids_of_department(profile.department_id)
    return students.student_ids_where(
        enrollment_ids=await visible_enrollment_ids(db, user), program_ids=programs
    )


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


async def counts_by_department_and_program(
    db: AsyncSession, user: Principal
) -> tuple[dict[str, int], dict[str, int]]:
    scope = await visible_ids(db, user)
    results: list[dict[uuid.UUID, int]] = []
    for column in (ResearchProject.department_id, ResearchProject.program_id):
        rows = await db.execute(
            select(column, func.count())
            .where(ResearchProject.id.in_(scope))
            .group_by(column)
        )
        results.append({key: total for key, total in rows})
    departments = await academic.department_names(db, results[0])
    programs = await academic.programs_by_id(db, results[1])
    return (
        {
            departments[key]: total
            for key, total in sorted(
                results[0].items(), key=lambda item: departments[item[0]]
            )
        },
        {
            programs[key].code: total
            for key, total in sorted(
                results[1].items(), key=lambda item: programs[item[0]].code
            )
        },
    )


async def active_ids(db: AsyncSession, user: Principal) -> Select[uuid.UUID]:
    return (await visible_ids(db, user)).where(ResearchProject.status == "ACTIVE")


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
    "DecisionAuthority",
    "Filters",
    "ResearchProject",
    "active_ids",
    "briefs",
    "can_edit",
    "counts_by_department_and_program",
    "decision_authority",
    "enrollment_ids_of_project",
    "is_supervised_by",
    "manages_department",
    "manages_scope",
    "mark_completed",
    "present",
    "projects_of_student",
    "record_change",
    "record_page",
    "require_edit",
    "require_manage",
    "require_view",
    "scoped_page",
    "search",
    "statistics",
    "visible_enrollment_ids",
    "visible_ids",
    "visible_student_ids",
]


from app.modules.research.activity import record_change, record_page  # noqa: E402
from app.modules.research.records import Filters, present  # noqa: E402
