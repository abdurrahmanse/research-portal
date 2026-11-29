"""The template catalogue."""

import uuid
from collections import defaultdict

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.workflow.repository import WorkflowRepository
from app.modules.workflow.schemas import DefinitionOut, TemplateOut


async def templates(db: AsyncSession) -> list[TemplateOut]:
    repo = WorkflowRepository(db)
    by_template: defaultdict[uuid.UUID, list[DefinitionOut]] = defaultdict(list)
    for item in await repo.definitions():
        by_template[item.template_id].append(DefinitionOut.model_validate(item))
    return [
        TemplateOut(
            id=t.id,
            name=t.name,
            level=t.level,
            version=t.version,
            is_active=t.is_active,
            stages=by_template[t.id],
        )
        for t in await repo.templates()
    ]
