import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    require_permission,
)
from app.modules.authentication.public import Permission, Principal
from app.modules.committees import schemas, service
from app.shared.schemas import Created

router = APIRouter(prefix="/committees", tags=["committees"])
Manager = Annotated[
    Principal, Depends(require_permission(Permission.COMMITTEES_MANAGE))
]


@router.get("")
async def list_committees(_: CurrentUser, db: Database) -> list[schemas.CommitteeOut]:
    return await service.directory(db)


@router.post("", status_code=201)
async def create_committee(
    body: schemas.CommitteeIn, actor: Manager, db: Database
) -> Created:
    return await service.create(db, actor, body)


@router.post("/{committee_id}/members", status_code=204)
async def add_member(
    committee_id: uuid.UUID,
    body: schemas.MemberIn,
    actor: Manager,
    db: Database,
) -> None:
    await service.add_member(db, actor, committee_id, body)


@router.post("/{committee_id}/projects", status_code=204)
async def give_mandate(
    committee_id: uuid.UUID,
    body: schemas.MandateIn,
    actor: Manager,
    db: Database,
) -> None:
    await service.give_mandate(db, actor, committee_id, body.project_id)
