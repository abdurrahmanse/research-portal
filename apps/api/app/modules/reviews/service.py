import uuid
from collections.abc import Callable
from datetime import date
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError

from app.core.errors import AppError
from app.modules import audit
from app.modules.authentication.public import Principal
from app.modules.committees import public as committees
from app.modules.proposals import public as proposals
from app.modules.research import public as research
from app.modules.reviews import rules
from app.modules.reviews.models import Decision
from app.modules.reviews.schemas import DecisionIn, DecisionOut, PendingOut
from app.modules.workflow import public as workflow
from app.shared.db import conflict, forbidden
from app.shared.schemas import Created, Page


async def list_decisions(
    db: AsyncSession, user: Principal, filters: research.Filters
) -> Page[DecisionOut]:
    async def committee_names(rows: list[Any]) -> Callable[[Any], dict[str, Any]]:
        names = await committees.committee_names(db, [r.committee_id for r in rows])
        return lambda r: {"committee": names.get(r.committee_id)}

    return await research.record_page(
        db, user, Decision, DecisionOut, filters, enrich=committee_names
    )


async def pending(db: AsyncSession, user: Principal) -> list[PendingOut]:
    waiting = await workflow.submitted(db, await research.visible_ids(db, user))
    projects = await research.briefs(db, [s.project_id for s in waiting])
    return [
        PendingOut(
            project_id=s.project_id,
            project_code=projects[s.project_id].code,
            project_title=projects[s.project_id].title,
            stage_id=s.id,
            stage_name=s.name,
            attempt=s.attempt,
        )
        for s in waiting
    ]


async def _require_authority(
    db: AsyncSession, user: Principal, body: DecisionIn
) -> uuid.UUID:
    """Returns the project id once the user may decide on it."""
    project = await research.require_view(db, user, body.project_id)
    authority = await research.decision_authority(db, user, project)
    if authority.conflicted:
        raise AppError(
            403,
            "CONFLICT_OF_INTEREST",
            "You supervise this research, so you cannot decide on it.",
        )
    if not authority.departmental and body.committee_id not in authority.committees:
        raise forbidden()
    return project.id


async def _roster_for(
    db: AsyncSession, project_id: uuid.UUID, committee_id: uuid.UUID | None
) -> list[dict[str, str]]:
    if committee_id is None:
        return []
    if committee_id not in await committees.of_project(db, project_id):
        raise conflict("That committee has no mandate over this project.")
    return await committees.roster(db, committee_id)


async def record(db: AsyncSession, user: Principal, body: DecisionIn) -> Created:
    project_id = await _require_authority(db, user, body)
    stages = await workflow.stages(db, [project_id])
    if not any(s.id == body.stage_id for s in stages):
        raise conflict("That stage does not belong to this project.")
    roster = await _roster_for(db, project_id, body.committee_id)
    try:
        stage, complete = await workflow.apply(
            db, body.stage_id, rules.ACTIONS[body.outcome], user.name
        )
        item = Decision(
            id=uuid.uuid4(),
            **body.model_dump(),
            stage_name=stage.name,
            attempt=stage.attempt,
            recorded_by=user.name,
            decided_on=date.today(),
            roster=roster,
        )
        db.add(item)
        if stage.required_document == "PROPOSAL":
            status = rules.proposal_status(body.outcome)
            await proposals.apply_decision(db, project_id, status)
        if complete:
            await research.mark_completed(db, project_id)
        audit.record(
            db,
            "decision.recorded",
            actor_id=user.id,
            target_type="decision",
            target_id=str(item.id),
            details={"outcome": body.outcome, "stage": stage.name},
        )
        await db.commit()
    except StaleDataError as error:
        await db.rollback()
        raise conflict("Someone else changed this stage. Reload and retry.") from error
    return Created(id=item.id)
