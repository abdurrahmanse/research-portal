import uuid
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import Field
from sqlalchemy import select

from app.modules import audit
from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.research import public as research
from app.modules.thesis.models import Thesis
from app.modules.workflow import public as workflow
from app.shared.db import conflict, forbidden
from app.shared.records import ProjectRecordOut
from app.shared.schemas import Created, Input, Page

router = APIRouter(prefix="/theses", tags=["thesis"])


class ThesisOut(ProjectRecordOut):
    title: str
    status: str
    similarity_percent: int | None
    submitted_on: date | None
    defense_on: date | None
    completed_on: date | None


class ThesisIn(Input):
    project_id: uuid.UUID
    title: str = Field(min_length=8, max_length=300)
    status: Literal["DRAFT", "SUBMITTED", "UNDER_EXAMINATION", "CORRECTIONS", "PASSED"]
    similarity_percent: int | None = Field(default=None, ge=0, le=100)
    defense_on: date | None = None


@router.get("")
async def list_theses(
    user: CurrentUser, db: Database, filters: Annotated[research.Filters, Depends()]
) -> Page[ThesisOut]:
    rows, next_cursor, projects = await research.scoped_page(
        db, user, Thesis, **filters.kwargs
    )
    return Page(
        items=research.present(ThesisOut, rows, projects), next_cursor=next_cursor
    )


@router.put("")
async def save_thesis(body: ThesisIn, user: CurrentUser, db: Database) -> Created:
    project = await research.require_edit(db, user, body.project_id)
    item = await db.scalar(select(Thesis).where(Thesis.project_id == project.id))
    passed = item is not None and item.status == "PASSED"
    # A final result needs departmental authority, and is not rewritten here.
    if body.status == "PASSED" or passed:
        if not await research.manages_department(db, user, project.department_id):
            raise forbidden()
        if await research.is_supervised_by(db, user, project.id):
            raise forbidden()
        if passed:
            raise conflict("A passed thesis is final.")
    if item is None:
        item = Thesis(id=uuid.uuid4(), project_id=project.id)
        db.add(item)
    for key, value in body.model_dump(exclude={"project_id"}).items():
        setattr(item, key, value)
    if body.status != "DRAFT" and item.submitted_on is None:
        item.submitted_on = date.today()
    if body.status == "PASSED":
        item.completed_on = date.today()
    label = body.status.replace("_", " ").lower()
    workflow.record_event(
        db, project.id, "thesis.updated", f"Thesis is now {label}", user.name
    )
    audit.record(
        db,
        "thesis.updated",
        actor_id=user.id,
        target_type="thesis",
        target_id=str(item.id),
        details={"status": body.status},
    )
    await db.commit()
    return Created(id=item.id)
