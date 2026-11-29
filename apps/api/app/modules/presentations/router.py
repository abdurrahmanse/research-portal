import uuid
from datetime import UTC, datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import AwareDatetime, Field
from sqlalchemy import select

from app.modules import audit
from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.committees import public as committees
from app.modules.presentations.models import Presentation
from app.modules.research import public as research
from app.modules.workflow import public as workflow
from app.shared.db import conflict, get_or_404
from app.shared.records import ProjectRecordOut
from app.shared.schemas import Created, Input, Page

router = APIRouter(prefix="/presentations", tags=["presentations"])


class PresentationOut(ProjectRecordOut):
    committee: str | None
    kind: str
    scheduled_at: datetime
    venue: str
    status: str
    remarks: str


class PresentationIn(Input):
    project_id: uuid.UUID
    committee_id: uuid.UUID | None = None
    kind: Literal["PROPOSAL", "PROGRESS", "PRE_DEFENSE", "FINAL_DEFENSE"]
    scheduled_at: AwareDatetime
    venue: str = Field(min_length=2, max_length=120)


class ResultIn(Input):
    status: Literal["COMPLETED", "CANCELLED"]
    remarks: str = Field(min_length=3, max_length=4000)


@router.get("")
async def list_presentations(
    user: CurrentUser,
    db: Database,
    filters: Annotated[research.Filters, Depends()],
    upcoming: bool = False,
) -> Page[PresentationOut]:
    where = []
    if upcoming:
        where = [
            Presentation.status == "SCHEDULED",
            Presentation.scheduled_at >= datetime.now(UTC),
        ]
    rows, next_cursor, projects = await research.scoped_page(
        db, user, Presentation, where=where, **filters.kwargs
    )
    names = await committees.committee_names(db, [r.committee_id for r in rows])
    return Page(
        items=research.present(
            PresentationOut,
            rows,
            projects,
            lambda r: {"committee": names.get(r.committee_id)},
        ),
        next_cursor=next_cursor,
    )


@router.post("", status_code=201)
async def schedule(body: PresentationIn, user: CurrentUser, db: Database) -> Created:
    await research.require_manage(db, user, body.project_id)
    clash = await db.scalar(
        select(Presentation.id).where(
            Presentation.venue == body.venue,
            Presentation.scheduled_at == body.scheduled_at,
            Presentation.status == "SCHEDULED",
        )
    )
    if clash:
        raise conflict("That venue is already booked at this time.")
    if body.committee_id:
        await committees.assign_to_project(db, body.project_id, body.committee_id)
    item = Presentation(id=uuid.uuid4(), **body.model_dump())
    db.add(item)
    label = body.kind.replace("_", " ").title()
    workflow.record_event(
        db,
        body.project_id,
        "presentation.scheduled",
        f"{label} presentation scheduled at {body.venue}",
        user.name,
    )
    audit.record(
        db,
        "presentation.scheduled",
        actor_id=user.id,
        target_type="presentation",
        target_id=str(item.id),
    )
    await db.commit()
    return Created(id=item.id)


@router.post("/{presentation_id}/result", status_code=204)
async def record_result(
    presentation_id: uuid.UUID, body: ResultIn, user: CurrentUser, db: Database
) -> None:
    item = await get_or_404(db, Presentation, presentation_id)
    await research.require_manage(db, user, item.project_id)
    if item.status != "SCHEDULED":
        raise conflict("This presentation is already closed.")
    item.status, item.remarks = body.status, body.remarks
    workflow.record_event(
        db,
        item.project_id,
        f"presentation.{body.status.lower()}",
        f"Presentation {body.status.lower()}",
        user.name,
    )
    await db.commit()
