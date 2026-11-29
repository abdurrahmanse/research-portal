from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.proposals import schemas, service
from app.modules.research import public as research
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/proposals", tags=["proposals"])
Filtering = Annotated[research.Filters, Depends()]


@router.get("")
async def list_proposals(
    user: CurrentUser, db: Database, filters: Filtering
) -> Page[schemas.ProposalOut]:
    return await service.list_proposals(db, user, filters)


@router.post("", status_code=201)
async def submit_proposal(
    body: schemas.ProposalIn, user: CurrentUser, db: Database
) -> Created:
    return await service.submit(db, user, body)
