from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.research import public as research
from app.modules.thesis import schemas, service
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/theses", tags=["thesis"])
Filtering = Annotated[research.Filters, Depends()]


@router.get("")
async def list_theses(
    user: CurrentUser, db: Database, filters: Filtering
) -> Page[schemas.ThesisOut]:
    return await service.list_theses(db, user, filters)


@router.put("")
async def save_thesis(
    body: schemas.ThesisIn, user: CurrentUser, db: Database
) -> Created:
    return await service.save(db, user, body)
