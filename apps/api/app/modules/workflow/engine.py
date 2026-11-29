"""Starting a project's stages and moving them. The caller commits."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.workflow.models import CaseEvent, StageInstance, WorkflowTemplate
from app.modules.workflow.queries import stages
from app.modules.workflow.records import Stage
from app.modules.workflow.repository import WorkflowRepository
from app.modules.workflow.rules import next_status
from app.shared.db import conflict


def record_event(
    db: AsyncSession, project_id: uuid.UUID, kind: str, message: str, actor: str
) -> None:
    """Adds a timeline entry to the caller's transaction."""
    db.add(
        CaseEvent(project_id=project_id, kind=kind, message=message, actor_name=actor)
    )


async def active_template(db: AsyncSession, level: str) -> WorkflowTemplate:
    template = await WorkflowRepository(db).active_template(level)
    if template is None:
        raise conflict(f"No workflow template exists for {level.title()} research.")
    return template


async def start(
    db: AsyncSession, project_id: uuid.UUID, template_id: uuid.UUID
) -> None:
    definitions = await WorkflowRepository(db).definitions(template_id)
    for index, definition in enumerate(definitions):
        db.add(
            StageInstance(
                project_id=project_id,
                definition_id=definition.id,
                status="OPEN" if index == 0 else "LOCKED",
            )
        )


async def apply(
    db: AsyncSession, stage_id: uuid.UUID, action: str, actor: str
) -> tuple[Stage, bool]:
    """Runs one transition. Returns the stage and whether every stage is approved.

    The caller checks permission and commits.
    """
    repo = WorkflowRepository(db)
    instance = await repo.instance(stage_id)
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
            unlocked = await repo.instance(following.id)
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
