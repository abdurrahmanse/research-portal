import uuid
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authentication.public import Principal
from app.modules.progress.models import ProgressReport
from app.modules.progress.schemas import ReportIn, ReportOut
from app.modules.research import public as research
from app.shared.schemas import Created, Page


async def list_reports(
    db: AsyncSession, user: Principal, filters: research.Filters
) -> Page[ReportOut]:
    return await research.record_page(db, user, ProgressReport, ReportOut, filters)


async def add(db: AsyncSession, user: Principal, body: ReportIn) -> Created:
    await research.require_edit(db, user, body.project_id)
    item = ProgressReport(
        id=uuid.uuid4(), **body.model_dump(), submitted_on=date.today()
    )
    db.add(item)
    research.record_change(
        db,
        user,
        body.project_id,
        "progress.reported",
        f"Progress report for {body.period}: {body.percent}%",
        target_type="progress_report",
        target_id=item.id,
    )
    await db.commit()
    return Created(id=item.id)
