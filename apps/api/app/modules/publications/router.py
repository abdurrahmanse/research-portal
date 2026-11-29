import uuid
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import Field

from app.modules import audit
from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.publications.models import Publication
from app.modules.research import public as research
from app.modules.workflow import public as workflow
from app.shared.db import get_or_404
from app.shared.records import ProjectRecordOut
from app.shared.schemas import Created, Input, Page

router = APIRouter(prefix="/publications", tags=["publications"])
Status = Literal[
    "DRAFT", "SUBMITTED", "UNDER_REVIEW", "ACCEPTED", "PUBLISHED", "REJECTED"
]


class PublicationOut(ProjectRecordOut):
    title: str
    authors: str
    venue: str
    venue_type: str
    status: str
    doi: str | None
    published_on: date | None


class PublicationIn(Input):
    project_id: uuid.UUID
    title: str = Field(min_length=8, max_length=300)
    authors: str = Field(min_length=2, max_length=500)
    venue: str = Field(min_length=2, max_length=200)
    venue_type: Literal["JOURNAL", "CONFERENCE"]
    status: Status = "DRAFT"
    doi: str | None = Field(default=None, max_length=120)
    published_on: date | None = None


class StatusIn(Input):
    status: Status
    published_on: date | None = None


@router.get("")
async def list_publications(
    user: CurrentUser, db: Database, filters: Annotated[research.Filters, Depends()]
) -> Page[PublicationOut]:
    rows, next_cursor, projects = await research.scoped_page(
        db, user, Publication, **filters.kwargs
    )
    return Page(
        items=research.present(PublicationOut, rows, projects),
        next_cursor=next_cursor,
    )


@router.post("", status_code=201)
async def add_publication(
    body: PublicationIn, user: CurrentUser, db: Database
) -> Created:
    await research.require_edit(db, user, body.project_id)
    item = Publication(id=uuid.uuid4(), **body.model_dump())
    db.add(item)
    workflow.record_event(
        db,
        body.project_id,
        "publication.added",
        f"Publication added: {body.title}",
        user.name,
    )
    audit.record(
        db,
        "publication.added",
        actor_id=user.id,
        target_type="publication",
        target_id=str(item.id),
    )
    await db.commit()
    return Created(id=item.id)


@router.post("/{publication_id}/status", status_code=204)
async def set_status(
    publication_id: uuid.UUID, body: StatusIn, user: CurrentUser, db: Database
) -> None:
    item = await get_or_404(db, Publication, publication_id)
    await research.require_edit(db, user, item.project_id)
    item.status = body.status
    item.published_on = body.published_on or item.published_on
    label = body.status.replace("_", " ").lower()
    workflow.record_event(
        db,
        item.project_id,
        "publication.status",
        f"Publication is now {label}",
        user.name,
    )
    await db.commit()
