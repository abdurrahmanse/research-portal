import uuid
from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import or_, select

from app.modules import audit
from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.research import public as access
from app.modules.research import service
from app.modules.research.models import ProjectStudent, ResearchProject
from app.modules.research.schemas import (
    ProjectDetail,
    ProjectIn,
    ProjectRow,
    ProjectStatusIn,
    ReopenIn,
    SupervisorIn,
)
from app.modules.students import public as students
from app.modules.workflow import public as workflow
from app.shared.db import conflict, paginate
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/projects", tags=["research"])


@router.get("")
async def list_projects(
    user: CurrentUser,
    db: Database,
    q: str | None = None,
    status: str | None = None,
    student_id: uuid.UUID | None = None,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
) -> Page[ProjectRow]:
    query = select(ResearchProject).where(
        ResearchProject.id.in_(await access.visible_ids(db, user))
    )
    if status:
        query = query.where(ResearchProject.status == status)
    if student_id:
        query = query.where(
            ResearchProject.id.in_(await access.projects_of_student(db, student_id))
        )
    if q:
        by_student = select(ProjectStudent.project_id).where(
            ProjectStudent.enrollment_id.in_(students.matching_enrollment_ids(q))
        )
        query = query.where(
            or_(
                ResearchProject.title.icontains(q, autoescape=True),
                ResearchProject.code.icontains(q, autoescape=True),
                ResearchProject.id.in_(by_student),
            )
        )
    projects, next_cursor = await paginate(db, query, ResearchProject, cursor, limit)
    return Page(items=await service.rows(db, projects), next_cursor=next_cursor)


@router.get("/{project_id}")
async def get_project(
    project_id: uuid.UUID, user: CurrentUser, db: Database
) -> ProjectDetail:
    return await service.detail(db, user, project_id)


@router.post("", status_code=201)
async def create_project(body: ProjectIn, user: CurrentUser, db: Database) -> Created:
    return Created(id=await service.create(db, user, body))


@router.post("/{project_id}/supervisors", status_code=204)
async def assign_supervisor(
    project_id: uuid.UUID, body: SupervisorIn, user: CurrentUser, db: Database
) -> None:
    await service.assign_supervisor(db, user, project_id, body.faculty_id, body.role)


@router.post("/{project_id}/status", status_code=204)
async def change_status(
    project_id: uuid.UUID, body: ProjectStatusIn, user: CurrentUser, db: Database
) -> None:
    project = await access.require_manage(db, user, project_id)
    if project.status == "COMPLETED":
        raise conflict("A completed project cannot be reopened here.")
    project.status = body.status
    workflow.record_event(
        db,
        project_id,
        "project.status",
        f"Status changed to {body.status.replace('_', ' ').lower()}: {body.reason}",
        user.name,
    )
    audit.record(
        db,
        "project.status_changed",
        actor_id=user.id,
        target_type="project",
        target_id=str(project_id),
        details={"status": body.status},
    )
    await db.commit()


@router.post("/{project_id}/stages/{stage_id}/submission", status_code=204)
async def submit_stage(
    project_id: uuid.UUID, stage_id: uuid.UUID, user: CurrentUser, db: Database
) -> None:
    await service.submit_stage(db, user, project_id, stage_id)


@router.post("/{project_id}/stages/{stage_id}/reopening", status_code=204)
async def reopen_stage(
    project_id: uuid.UUID,
    stage_id: uuid.UUID,
    body: ReopenIn,
    user: CurrentUser,
    db: Database,
) -> None:
    await service.reopen_stage(db, user, project_id, stage_id, body.reason)
