"""dashboard module."""

from fastapi import APIRouter

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.dashboard import schemas, service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("")
async def dashboard(user: CurrentUser, db: Database) -> schemas.Dashboard:
    return await service.overview(db, user)
