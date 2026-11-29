from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.progress import schemas, service
from app.modules.research import public as research
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/progress-reports", tags=["progress"])
Filtering = Annotated[research.Filters, Depends()]


@router.get("")
async def list_reports(
    user: CurrentUser, db: Database, filters: Filtering
) -> Page[schemas.ReportOut]:
    return await service.list_reports(db, user, filters)


@router.post("", status_code=201)
async def add_report(
    body: schemas.ReportIn, user: CurrentUser, db: Database
) -> Created:
    return await service.add(db, user, body)
