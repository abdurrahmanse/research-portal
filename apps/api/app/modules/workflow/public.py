import uuid
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.workflow.models import (
    CaseEvent,
    StageDefinition,
    StageInstance,
    WorkflowTemplate,
)
from app.modules.workflow.rules import next_status
from app.shared.db import conflict, get_or_404


@dataclass(frozen=True, slots=True)
class Stage:
    id: uuid.UUID
    project_id: uuid.UUID
    position: int
    name: str
    stage_type: str
    required_document: str | None
    status: str
    attempt: int


@dataclass(frozen=True, slots=True)
class Event:
    project_id: uuid.UUID
    kind: str
    message: str
    actor_name: str
    occurred_at: datetime


def record_event(
    db: AsyncSession, project_id: uuid.UUID, kind: str, message: str, actor: str
) -> None:
    """Adds a timeline entry to the caller's transaction."""
    db.add(
        CaseEvent(project_id=project_id, kind=kind, message=message, actor_name=actor)
    )


async def active_template(db: AsyncSession, level: str) -> WorkflowTemplate:
    template = await db.scalar(
        select(WorkflowTemplate)
        .where(WorkflowTemplate.level == level, WorkflowTemplate.is_active)
        .order_by(WorkflowTemplate.version.desc())
        .limit(1)
    )
    if template is None:
        raise conflict(f"No workflow template exists for {level.title()} research.")
    return template


async def start(
    db: AsyncSession, project_id: uuid.UUID, template_id: uuid.UUID
) -> None:
    definitions = await db.scalars(
        select(StageDefinition)
        .where(StageDefinition.template_id == template_id)
        .order_by(StageDefinition.position)
    )
    for index, definition in enumerate(definitions):
        db.add(
            StageInstance(
                project_id=project_id,
                definition_id=definition.id,
                status="OPEN" if index == 0 else "LOCKED",
            )
        )


async def stages(db: AsyncSession, project_ids: Iterable[uuid.UUID]) -> list[Stage]:
    rows = await db.execute(
        select(StageInstance, StageDefinition)
        .join(StageDefinition, StageDefinition.id == StageInstance.definition_id)
        .where(StageInstance.project_id.in_(set(project_ids)))
        .order_by(StageInstance.project_id, StageDefinition.position)
    )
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
    ids = await db.scalars(
        select(StageInstance.project_id).where(
            StageInstance.status == "SUBMITTED",
            StageInstance.project_id.in_(project_ids),
        )
    )
    return [s for s in await stages(db, list(ids)) if s.status == "SUBMITTED"]


async def current_stage_counts(
    db: AsyncSession, project_ids: Select[uuid.UUID]
) -> dict[str, int]:
    """How many projects are at each stage: the first one not yet approved."""
    ids = list(
        await db.scalars(
            select(StageInstance.project_id)
            .where(StageInstance.project_id.in_(project_ids))
            .distinct()
        )
    )
    current: dict[uuid.UUID, str] = {}
    for stage in await stages(db, ids):
        if stage.status != "APPROVED":
            current.setdefault(stage.project_id, stage.name)
    totals: dict[str, int] = {}
    for name in sorted(current.values()):
        totals[name] = totals.get(name, 0) + 1
    return totals


async def apply(
    db: AsyncSession, stage_id: uuid.UUID, action: str, actor: str
) -> tuple[Stage, bool]:
    """Runs one transition. Returns the stage and whether every stage is approved.

    The caller checks permission and commits.
    """
    instance = await get_or_404(db, StageInstance, stage_id)
    new = next_status(instance.status, action)
    if action == "submit" and instance.status == "REVISION_REQUIRED":
        instance.attempt += 1
    instance.status = new
    await db.flush()
    ordered = await stages(db, [instance.project_id])
    current = next(s for s in ordered if s.id == stage_id)
    if new == "APPROVED":
        following = next((s for s in ordered if s.position > current.position), None)
        if following and following.status == "LOCKED":
            unlocked = await get_or_404(db, StageInstance, following.id)
            unlocked.status = "OPEN"
    record_event(
        db,
        instance.project_id,
        f"stage.{new.lower()}",
        f"{current.name}: {new.replace('_', ' ').lower()} (attempt {current.attempt})",
        actor,
    )
    complete = new == "APPROVED" and all(s.status == "APPROVED" for s in ordered)
    return current, complete


async def timeline(
    db: AsyncSession, project_ids: Iterable[uuid.UUID] | object, limit: int = 200
) -> list[Event]:
    """`project_ids` may be a collection or a SELECT of ids."""
    scope = set(project_ids) if isinstance(project_ids, (list, set)) else project_ids
    rows = await db.scalars(
        select(CaseEvent)
        .where(CaseEvent.project_id.in_(scope))  # type: ignore[arg-type]
        .order_by(CaseEvent.occurred_at.desc(), CaseEvent.created_at.desc())
        .limit(limit)
    )
    return [
        Event(r.project_id, r.kind, r.message, r.actor_name, r.occurred_at)
        for r in rows
    ]


__all__ = [
    "Event",
    "Stage",
    "active_template",
    "apply",
    "current_stage_counts",
    "record_event",
    "stages",
    "start",
    "submitted",
    "timeline",
]
