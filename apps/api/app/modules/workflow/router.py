import uuid
from collections import defaultdict

from fastapi import APIRouter
from sqlalchemy import select

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.workflow.models import StageDefinition, WorkflowTemplate
from app.shared.schemas import Output

router = APIRouter(prefix="/workflow-templates", tags=["workflow"])


class DefinitionOut(Output):
    position: int
    name: str
    stage_type: str
    required_document: str | None


class TemplateOut(Output):
    id: uuid.UUID
    name: str
    level: str
    version: int
    is_active: bool
    stages: list[DefinitionOut]


@router.get("")
async def templates(_: CurrentUser, db: Database) -> list[TemplateOut]:
    by_template: defaultdict[uuid.UUID, list[DefinitionOut]] = defaultdict(list)
    for item in await db.scalars(
        select(StageDefinition).order_by(StageDefinition.position)
    ):
        by_template[item.template_id].append(DefinitionOut.model_validate(item))
    rows = await db.scalars(select(WorkflowTemplate).order_by(WorkflowTemplate.name))
    return [
        TemplateOut(
            id=t.id,
            name=t.name,
            level=t.level,
            version=t.version,
            is_active=t.is_active,
            stages=by_template[t.id],
        )
        for t in rows
    ]
