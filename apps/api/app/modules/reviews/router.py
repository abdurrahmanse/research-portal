from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.research import public as research
from app.modules.reviews import schemas, service
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.get("")
async def list_decisions(
    user: CurrentUser, db: Database, filters: Annotated[research.Filters, Depends()]
) -> Page[schemas.DecisionOut]:
    return await service.list_decisions(db, user, filters)


@router.get("/pending")
async def pending(user: CurrentUser, db: Database) -> list[schemas.PendingOut]:
    """Submitted stages in the projects this user can see."""
    return await service.pending(db, user)


@router.post("", status_code=201)
async def record_decision(
    body: schemas.DecisionIn, user: CurrentUser, db: Database
) -> Created:
    return await service.record(db, user, body)
