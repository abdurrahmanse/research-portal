import uuid
from typing import Annotated

from fastapi import APIRouter, Query

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.research import catalog, schemas, service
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
) -> Page[schemas.ProjectRow]:
    return await catalog.list_projects(
        db,
        user,
        term=q,
        status=status,
        student_id=student_id,
        cursor=cursor,
        limit=limit,
    )


@router.get("/{project_id}")
async def get_project(
    project_id: uuid.UUID, user: CurrentUser, db: Database
) -> schemas.ProjectDetail:
    return await catalog.detail(db, user, project_id)


@router.post("", status_code=201)
async def create_project(
    body: schemas.ProjectIn, user: CurrentUser, db: Database
) -> Created:
    return Created(id=await service.create(db, user, body))


@router.post("/{project_id}/supervisors", status_code=204)
async def assign_supervisor(
    project_id: uuid.UUID,
    body: schemas.SupervisorIn,
    user: CurrentUser,
    db: Database,
) -> None:
    await service.assign_supervisor(db, user, project_id, body.faculty_id, body.role)


@router.post("/{project_id}/status", status_code=204)
async def change_status(
    project_id: uuid.UUID,
    body: schemas.ProjectStatusIn,
    user: CurrentUser,
    db: Database,
) -> None:
    await service.change_status(db, user, project_id, body.status, body.reason)


@router.post("/{project_id}/stages/{stage_id}/submission", status_code=204)
async def submit_stage(
    project_id: uuid.UUID, stage_id: uuid.UUID, user: CurrentUser, db: Database
) -> None:
    await service.submit_stage(db, user, project_id, stage_id)


@router.post("/{project_id}/stages/{stage_id}/reopening", status_code=204)
async def reopen_stage(
    project_id: uuid.UUID,
    stage_id: uuid.UUID,
    body: schemas.ReopenIn,
    user: CurrentUser,
    db: Database,
) -> None:
    await service.reopen_stage(db, user, project_id, stage_id, body.reason)
