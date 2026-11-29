import uuid
from collections.abc import Iterable, Sequence
from typing import Any

from sqlalchemy import Row, Select, select

from app.modules.workflow.models import (
    CaseEvent,
    StageDefinition,
    StageInstance,
    WorkflowTemplate,
)
from app.shared.db import get_or_404
from app.shared.repository import BaseRepository


class WorkflowRepository(BaseRepository):
    async def templates(self) -> Sequence[WorkflowTemplate]:
        query = select(WorkflowTemplate).order_by(WorkflowTemplate.name)
        return (await self.db.scalars(query)).all()

    async def active_template(self, level: str) -> WorkflowTemplate | None:
        query = (
            select(WorkflowTemplate)
            .where(WorkflowTemplate.level == level, WorkflowTemplate.is_active)
            .order_by(WorkflowTemplate.version.desc())
            .limit(1)
        )
        return await self.db.scalar(query)

    async def definitions(
        self, template_id: uuid.UUID | None = None
    ) -> Sequence[StageDefinition]:
        query = select(StageDefinition).order_by(StageDefinition.position)
        if template_id:
            query = query.where(StageDefinition.template_id == template_id)
        return (await self.db.scalars(query)).all()

    async def instance(self, stage_id: uuid.UUID) -> StageInstance:
        return await get_or_404(self.db, StageInstance, stage_id)

    async def instances_with_definitions(
        self, project_ids: Iterable[uuid.UUID]
    ) -> Sequence[Row[StageInstance, StageDefinition]]:
        query = (
            select(StageInstance, StageDefinition)
            .join(StageDefinition, StageDefinition.id == StageInstance.definition_id)
            .where(StageInstance.project_id.in_(set(project_ids)))
            .order_by(StageInstance.project_id, StageDefinition.position)
        )
        return (await self.db.execute(query)).all()

    async def projects_with_submitted_stage(
        self, project_ids: Select[uuid.UUID]
    ) -> list[uuid.UUID]:
        query = select(StageInstance.project_id).where(
            StageInstance.status == "SUBMITTED",
            StageInstance.project_id.in_(project_ids),
        )
        return list(await self.db.scalars(query))

    async def projects_with_stages(
        self, project_ids: Select[uuid.UUID]
    ) -> list[uuid.UUID]:
        query = (
            select(StageInstance.project_id)
            .where(StageInstance.project_id.in_(project_ids))
            .distinct()
        )
        return list(await self.db.scalars(query))

    async def events(self, scope: Any, limit: int) -> Sequence[CaseEvent]:
        query = (
            select(CaseEvent)
            .where(CaseEvent.project_id.in_(scope))
            .order_by(CaseEvent.occurred_at.desc(), CaseEvent.created_at.desc())
            .limit(limit)
        )
        return (await self.db.scalars(query)).all()
