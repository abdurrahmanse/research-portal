"""The record-level access policy.

Account permissions come from the central policy. Here they are combined with
scope: department for coordinators, and supervision or committee mandate for
faculty. Every project-related module must use these functions.
"""

import uuid
from dataclasses import dataclass

from sqlalchemy import ColumnElement, Select, false, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.academic_structure import public as academic
from app.modules.authentication.public import Permission, Principal
from app.modules.committees import public as committees
from app.modules.faculty import public as faculty
from app.modules.research import repository
from app.modules.research.models import ResearchProject
from app.modules.research.repository import ResearchRepository
from app.modules.students import public as students
from app.modules.supervisors import public as supervisors
from app.shared.db import forbidden, not_found


async def visible_ids(db: AsyncSession, user: Principal) -> Select[uuid.UUID]:
    """A SELECT of the project ids this user may see."""
    query = repository.project_ids()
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
    project = await ResearchRepository(db).find_in_scope(project_id, scope)
    if project is None:
        # The same answer for hidden and missing records.
        raise not_found()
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


async def visible_enrollment_ids(
    db: AsyncSession, user: Principal
) -> Select[uuid.UUID]:
    return repository.enrollment_ids_in(await visible_ids(db, user))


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
