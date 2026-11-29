import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.presentations import schemas, service
from app.modules.research import public as research
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/presentations", tags=["presentations"])
Filtering = Annotated[research.Filters, Depends()]


@router.get("")
async def list_presentations(
    user: CurrentUser, db: Database, filters: Filtering, upcoming: bool = False
) -> Page[schemas.PresentationOut]:
    return await service.list_presentations(db, user, filters, upcoming)


@router.post("", status_code=201)
async def schedule(
    body: schemas.PresentationIn, user: CurrentUser, db: Database
) -> Created:
    return await service.schedule(db, user, body)


@router.post("/{presentation_id}/result", status_code=204)
async def record_result(
    presentation_id: uuid.UUID,
    body: schemas.ResultIn,
    user: CurrentUser,
    db: Database,
) -> None:
    await service.record_result(db, user, presentation_id, body)
