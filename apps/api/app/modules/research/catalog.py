"""Reading the project list and one project."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authentication.public import Principal
from app.modules.faculty import public as faculty
from app.modules.research import lookups, policy
from app.modules.research.presenter import project_rows
from app.modules.research.repository import ResearchRepository
from app.modules.research.schemas import (
    EventOut,
    ProjectDetail,
    ProjectRow,
    StageOut,
    SupervisorRef,
)
from app.modules.supervisors import public as supervisors
from app.modules.workflow import public as workflow
from app.shared.schemas import Page


async def list_projects(
    db: AsyncSession,
    user: Principal,
    *,
    term: str | None,
    status: str | None,
    student_id: uuid.UUID | None,
    cursor: str | None,
    limit: int,
) -> Page[ProjectRow]:
    projects, next_cursor = await ResearchRepository(db).page(
        await policy.visible_ids(db, user),
        status=status,
        of_student=(
            await lookups.projects_of_student(db, student_id) if student_id else None
        ),
        term=term,
        cursor=cursor,
        limit=limit,
    )
    return Page(items=await project_rows(db, projects), next_cursor=next_cursor)


async def detail(
    db: AsyncSession, user: Principal, project_id: uuid.UUID
) -> ProjectDetail:
    project = await policy.require_view(db, user, project_id)
    row = (await project_rows(db, [project]))[0]
    assignments = await supervisors.history(db, [project.id])
    names = await faculty.faculty_names(db, [a.faculty_id for a in assignments])
    authority = await policy.decision_authority(db, user, project)
    return ProjectDetail(
        **row.model_dump(),
        abstract=project.abstract,
        supervision=[
            SupervisorRef(
                faculty_id=a.faculty_id,
                name=names[a.faculty_id],
                role=a.role,
                started_on=a.started_on,
                ended_on=a.ended_on,
            )
            for a in assignments
        ],
        stages=[
            StageOut.model_validate(s, from_attributes=True)
            for s in await workflow.stages(db, [project.id])
        ],
        timeline=[
            EventOut.model_validate(e, from_attributes=True)
            for e in await workflow.timeline(db, [project.id])
        ],
        can_edit=await policy.can_edit(db, user, project),
        can_manage=await policy.manages_department(db, user, project.department_id),
        can_decide=authority.can_decide,
        decides_for_department=authority.departmental and not authority.conflicted,
        decision_committees=(
            [] if authority.conflicted else list(authority.committees)
        ),
    )
