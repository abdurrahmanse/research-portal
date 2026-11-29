import uuid
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import Field
from sqlalchemy.orm.exc import StaleDataError

from app.modules import audit
from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.authentication.public import Permission
from app.modules.committees import public as committees
from app.modules.faculty import public as faculty
from app.modules.proposals import public as proposals
from app.modules.research import public as research
from app.modules.reviews.models import Decision
from app.modules.supervisors import public as supervisors
from app.modules.workflow import public as workflow
from app.shared.db import conflict, forbidden
from app.shared.records import ProjectRecordOut
from app.shared.schemas import Created, Input, Output, Page

router = APIRouter(prefix="/reviews", tags=["reviews"])
_ACTIONS = {
    "APPROVED": "approve",
    "CONDITIONAL": "approve",
    "REVISION_REQUIRED": "request_revision",
    "REJECTED": "reject",
}


class RosterEntry(Output):
    name: str
    role: str


class DecisionOut(ProjectRecordOut):
    stage_name: str
    attempt: int
    committee: str | None
    outcome: str
    comment: str
    resolution_no: str | None
    decided_by: str
    recorded_by: str
    decided_on: date
    roster: list[RosterEntry]


class DecisionIn(Input):
    project_id: uuid.UUID
    stage_id: uuid.UUID
    committee_id: uuid.UUID | None = None
    outcome: Literal["APPROVED", "CONDITIONAL", "REVISION_REQUIRED", "REJECTED"]
    comment: str = Field(min_length=5, max_length=4000)
    resolution_no: str | None = Field(default=None, max_length=60)
    decided_by: str = Field(min_length=2, max_length=160)


class PendingOut(Output):
    project_id: uuid.UUID
    project_code: str
    project_title: str
    stage_id: uuid.UUID
    stage_name: str
    attempt: int


@router.get("")
async def list_decisions(
    user: CurrentUser, db: Database, filters: Annotated[research.Filters, Depends()]
) -> Page[DecisionOut]:
    rows, next_cursor, projects = await research.scoped_page(
        db, user, Decision, **filters.kwargs
    )
    names = await committees.committee_names(db, [r.committee_id for r in rows])
    return Page(
        items=research.present(
            DecisionOut,
            rows,
            projects,
            lambda r: {"committee": names.get(r.committee_id)},
        ),
        next_cursor=next_cursor,
    )


@router.get("/pending")
async def pending(user: CurrentUser, db: Database) -> list[PendingOut]:
    """Submitted stages in the projects this user can see."""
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


@router.post("", status_code=201)
async def record_decision(body: DecisionIn, user: CurrentUser, db: Database) -> Created:
    project = await research.require_view(db, user, body.project_id)
    allowed = (
        Permission.DECISIONS_RECORD in user.permissions
        and await research.manages_department(db, user, project.department_id)
    )
    if not allowed and body.committee_id:
        profile = await faculty.profile_for_user(db, user.id)
        # A committee chair may decide, but never on a project they supervise.
        allowed = bool(
            profile
            and await committees.is_chair_for(
                db, body.committee_id, profile.id, project.id
            )
            and not await supervisors.is_active_supervisor(db, project.id, profile.id)
        )
    if not allowed:
        raise forbidden()
    stages = await workflow.stages(db, [project.id])
    if not any(s.id == body.stage_id for s in stages):
        raise conflict("That stage does not belong to this project.")
    roster: list[dict[str, str]] = []
    if body.committee_id:
        if body.committee_id not in await committees.of_project(db, project.id):
            raise conflict("That committee has no mandate over this project.")
        roster = await committees.roster(db, body.committee_id)
    try:
        stage, complete = await workflow.apply(
            db, body.stage_id, _ACTIONS[body.outcome], user.name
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
            status = "APPROVED" if body.outcome == "CONDITIONAL" else body.outcome
            await proposals.apply_decision(db, project.id, status)
        if complete:
            await research.mark_completed(db, project.id)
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
