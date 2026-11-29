"""Reading stages and timelines."""

import uuid
from collections import Counter
from collections.abc import Iterable

from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.workflow.records import Event, Stage
from app.modules.workflow.repository import WorkflowRepository


async def stages(db: AsyncSession, project_ids: Iterable[uuid.UUID]) -> list[Stage]:
    rows = await WorkflowRepository(db).instances_with_definitions(project_ids)
    return [
        Stage(
            i.id,
            i.project_id,
            d.position,
            d.name,
            d.stage_type,
            d.required_document,
            i.status,
            i.attempt,
        )
        for i, d in rows
    ]


async def submitted(db: AsyncSession, project_ids: Select[uuid.UUID]) -> list[Stage]:
    ids = await WorkflowRepository(db).projects_with_submitted_stage(project_ids)
    return [s for s in await stages(db, ids) if s.status == "SUBMITTED"]


async def current_stage_counts(
    db: AsyncSession, project_ids: Select[uuid.UUID]
) -> dict[str, int]:
    """How many projects are at each stage: the first one not yet approved."""
    ids = await WorkflowRepository(db).projects_with_stages(project_ids)
    current: dict[uuid.UUID, str] = {}
    for stage in await stages(db, ids):
        if stage.status != "APPROVED":
            current.setdefault(stage.project_id, stage.name)
    return dict(sorted(Counter(current.values()).items()))


async def timeline(
    db: AsyncSession, project_ids: Iterable[uuid.UUID] | object, limit: int = 200
) -> list[Event]:
    """`project_ids` may be a collection or a SELECT of ids."""
    scope = set(project_ids) if isinstance(project_ids, (list, set)) else project_ids
    rows = await WorkflowRepository(db).events(scope, limit)
    return [
        Event(r.project_id, r.kind, r.message, r.actor_name, r.occurred_at)
        for r in rows
    ]
