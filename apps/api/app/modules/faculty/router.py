from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    require_permission,
)
from app.modules.authentication.public import Permission, Principal
from app.modules.faculty import schemas, service
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/faculty", tags=["faculty"])
Manager = Annotated[Principal, Depends(require_permission(Permission.FACULTY_MANAGE))]


@router.get("")
async def list_faculty(
    _: CurrentUser,
    db: Database,
    q: str | None = None,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> Page[schemas.FacultyOut]:
    return await service.list_faculty(db, q, cursor, limit)


@router.post("", status_code=201)
async def create_faculty(
    body: schemas.FacultyIn, actor: Manager, db: Database
) -> Created:
    return await service.create(db, actor, body)
