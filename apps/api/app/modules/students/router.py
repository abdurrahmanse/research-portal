import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    require_permission,
)
from app.modules.authentication.public import Permission, Principal
from app.modules.students import schemas, service
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/students", tags=["students"])
Manager = Annotated[Principal, Depends(require_permission(Permission.STUDENTS_MANAGE))]


@router.get("")
async def list_students(
    user: CurrentUser,
    db: Database,
    q: str | None = None,
    program_id: uuid.UUID | None = None,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
) -> Page[schemas.StudentOut]:
    return await service.list_students(
        db, user, term=q, program_id=program_id, cursor=cursor, limit=limit
    )


@router.get("/{student_id}")
async def get_student(
    student_id: uuid.UUID, user: CurrentUser, db: Database
) -> schemas.StudentOut:
    return await service.get(db, user, student_id)


@router.post("", status_code=201)
async def create_student(
    body: schemas.StudentIn, actor: Manager, db: Database
) -> Created:
    return await service.create(db, actor, body)
