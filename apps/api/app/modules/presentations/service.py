import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authentication.public import Principal
from app.modules.committees import public as committees
from app.modules.presentations.models import Presentation
from app.modules.presentations.repository import (
    PresentationRepository,
    scheduled_after,
)
from app.modules.presentations.schemas import (
    PresentationIn,
    PresentationOut,
    ResultIn,
)
from app.modules.research import public as research
from app.modules.workflow import public as workflow
from app.shared.db import conflict
from app.shared.schemas import Created, Page


async def list_presentations(
    db: AsyncSession, user: Principal, filters: research.Filters, upcoming: bool
) -> Page[PresentationOut]:
    async def committee_names(rows: list[Any]) -> Callable[[Any], dict[str, Any]]:
        names = await committees.committee_names(db, [r.committee_id for r in rows])
        return lambda r: {"committee": names.get(r.committee_id)}

    return await research.record_page(
        db,
        user,
        Presentation,
        PresentationOut,
        filters,
        where=scheduled_after(datetime.now(UTC)) if upcoming else (),
        enrich=committee_names,
    )


async def schedule(db: AsyncSession, user: Principal, body: PresentationIn) -> Created:
    await research.require_manage(db, user, body.project_id)
    if await PresentationRepository(db).venue_taken(body.venue, body.scheduled_at):
        raise conflict("That venue is already booked at this time.")
    if body.committee_id:
        await committees.assign_to_project(db, body.project_id, body.committee_id)
    item = Presentation(id=uuid.uuid4(), **body.model_dump())
    db.add(item)
    label = body.kind.replace("_", " ").title()
    research.record_change(
        db,
        user,
        body.project_id,
        "presentation.scheduled",
        f"{label} presentation scheduled at {body.venue}",
        target_type="presentation",
        target_id=item.id,
    )
    await db.commit()
    return Created(id=item.id)


async def record_result(
    db: AsyncSession, user: Principal, presentation_id: uuid.UUID, body: ResultIn
) -> None:
    item = await PresentationRepository(db).get(presentation_id)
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
