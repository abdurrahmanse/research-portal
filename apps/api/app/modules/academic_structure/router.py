from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.academic_structure import schemas, service
from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    require_permission,
)
from app.modules.authentication.public import Permission, Principal
from app.shared.schemas import Created

router = APIRouter(prefix="/academic", tags=["academic structure"])
Manager = Annotated[Principal, Depends(require_permission(Permission.STRUCTURE_MANAGE))]


@router.get("")
async def structure(_: CurrentUser, db: Database) -> schemas.Structure:
    return await service.structure(db)


@router.post("/departments", status_code=201)
async def create_department(
    body: schemas.DepartmentIn, actor: Manager, db: Database
) -> Created:
    return await service.create_department(db, actor, body)


@router.post("/programs", status_code=201)
async def create_program(
    body: schemas.ProgramIn, actor: Manager, db: Database
) -> Created:
    return await service.create_program(db, actor, body)
