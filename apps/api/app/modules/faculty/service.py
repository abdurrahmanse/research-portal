import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.academic_structure import public as academic
from app.modules.authentication.public import Principal
from app.modules.faculty.models import FacultyProfile
from app.modules.faculty.repository import FacultyRepository
from app.modules.faculty.schemas import FacultyIn, FacultyOut
from app.shared.db import conflict
from app.shared.schemas import Created, Page


async def list_faculty(
    db: AsyncSession, term: str | None, cursor: str | None, limit: int
) -> Page[FacultyOut]:
    rows, next_cursor = await FacultyRepository(db).page(term, cursor, limit)
    names = await academic.department_names(db, [r.department_id for r in rows])
    return Page(
        items=[
            FacultyOut(
                id=r.id,
                name=r.name,
                email=r.email,
                designation=r.designation,
                department_id=r.department_id,
                department=names[r.department_id],
                is_external=r.is_external,
            )
            for r in rows
        ],
        next_cursor=next_cursor,
    )


async def create(db: AsyncSession, actor: Principal, body: FacultyIn) -> Created:
    await academic.require_department(db, body.department_id)
    item = FacultyProfile(id=uuid.uuid4(), **body.model_dump())
    db.add(item)
    audit.record(
        db,
        "faculty.created",
        actor_id=actor.id,
        target_type="faculty",
        target_id=str(item.id),
    )
    try:
        await db.commit()
    except IntegrityError as error:
        await db.rollback()
        raise conflict("A faculty profile with this email already exists.") from error
    return Created(id=item.id)
