import uuid
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authentication.public import Principal
from app.modules.research import public as research
from app.modules.thesis import rules
from app.modules.thesis.models import Thesis
from app.modules.thesis.repository import ThesisRepository
from app.modules.thesis.schemas import ThesisIn, ThesisOut
from app.shared.db import conflict, forbidden
from app.shared.schemas import Created, Page


async def list_theses(
    db: AsyncSession, user: Principal, filters: research.Filters
) -> Page[ThesisOut]:
    return await research.record_page(db, user, Thesis, ThesisOut, filters)


async def _require_final_authority(
    db: AsyncSession, user: Principal, project_id: uuid.UUID, department_id: uuid.UUID
) -> None:
    """A final result is a decision: departmental, and without conflict."""
    if not await research.manages_department(db, user, department_id):
        raise forbidden()
    if await research.is_supervised_by(db, user, project_id):
        raise forbidden()


async def save(db: AsyncSession, user: Principal, body: ThesisIn) -> Created:
    project = await research.require_edit(db, user, body.project_id)
    item = await ThesisRepository(db).of_project(project.id)
    passed = item is not None and item.status == "PASSED"
    if body.status == "PASSED" or passed:
        await _require_final_authority(db, user, project.id, project.department_id)
        if passed:
            raise conflict("A passed thesis is final.")
    if item is None:
        item = Thesis(id=uuid.uuid4(), project_id=project.id)
        db.add(item)
    rules.apply(item, body, date.today())
    label = body.status.replace("_", " ").lower()
    research.record_change(
        db,
        user,
        project.id,
        "thesis.updated",
        f"Thesis is now {label}",
        target_type="thesis",
        target_id=item.id,
        details={"status": body.status},
    )
    await db.commit()
    return Created(id=item.id)
