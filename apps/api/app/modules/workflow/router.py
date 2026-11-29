from fastapi import APIRouter

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.workflow import schemas, service

router = APIRouter(prefix="/workflow-templates", tags=["workflow"])


@router.get("")
async def templates(_: CurrentUser, db: Database) -> list[schemas.TemplateOut]:
    return await service.templates(db)
