import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.publications import schemas, service
from app.modules.research import public as research
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/publications", tags=["publications"])
Filtering = Annotated[research.Filters, Depends()]


@router.get("")
async def list_publications(
    user: CurrentUser, db: Database, filters: Filtering
) -> Page[schemas.PublicationOut]:
    return await service.list_publications(db, user, filters)


@router.post("", status_code=201)
async def add_publication(
    body: schemas.PublicationIn, user: CurrentUser, db: Database
) -> Created:
    return await service.add(db, user, body)


@router.post("/{publication_id}/status", status_code=204)
async def set_status(
    publication_id: uuid.UUID,
    body: schemas.PublicationStatusIn,
    user: CurrentUser,
    db: Database,
) -> None:
    await service.set_status(db, user, publication_id, body)
