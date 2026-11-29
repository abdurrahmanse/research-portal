import uuid
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import Field

from app.modules import audit
from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.progress.models import ProgressReport
from app.modules.research import public as research
from app.modules.workflow import public as workflow
from app.shared.records import ProjectRecordOut
from app.shared.schemas import Created, Input, Page

router = APIRouter(prefix="/progress-reports", tags=["progress"])


class ReportOut(ProjectRecordOut):
    period: str
    summary: str
    percent: int
    feedback: str
    submitted_on: date


class ReportIn(Input):
    project_id: uuid.UUID
    period: str = Field(min_length=3, max_length=60)
    summary: str = Field(min_length=10, max_length=6000)
    percent: int = Field(ge=0, le=100)
    feedback: str = Field(default="", max_length=4000)


@router.get("")
async def list_reports(
    user: CurrentUser, db: Database, filters: Annotated[research.Filters, Depends()]
) -> Page[ReportOut]:
    rows, next_cursor, projects = await research.scoped_page(
        db, user, ProgressReport, **filters.kwargs
    )
    return Page(
        items=research.present(ReportOut, rows, projects), next_cursor=next_cursor
    )


@router.post("", status_code=201)
async def add_report(body: ReportIn, user: CurrentUser, db: Database) -> Created:
    await research.require_edit(db, user, body.project_id)
    item = ProgressReport(
        id=uuid.uuid4(), **body.model_dump(), submitted_on=date.today()
    )
    db.add(item)
    workflow.record_event(
        db,
        body.project_id,
        "progress.reported",
        f"Progress report for {body.period}: {body.percent}%",
        user.name,
    )
    audit.record(
        db,
        "progress.reported",
        actor_id=user.id,
        target_type="progress_report",
        target_id=str(item.id),
    )
    await db.commit()
    return Created(id=item.id)
