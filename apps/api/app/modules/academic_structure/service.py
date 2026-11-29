from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.academic_structure.models import Department, Program
from app.modules.academic_structure.repository import AcademicRepository
from app.modules.academic_structure.schemas import (
    DepartmentIn,
    ProgramIn,
    Structure,
)
from app.modules.authentication.public import Principal
from app.shared.db import conflict
from app.shared.schemas import Created


async def structure(db: AsyncSession) -> Structure:
    repo = AcademicRepository(db)
    return Structure.model_validate(
        {
            "departments": await repo.departments(),
            "programs": await repo.programs(),
            "sessions": await repo.sessions(),
        },
        from_attributes=True,
    )


async def _save(
    db: AsyncSession, actor: Principal, item: Department | Program, kind: str
) -> Created:
    db.add(item)
    try:
        await db.flush()
    except IntegrityError as error:
        await db.rollback()
        raise conflict("That code is already used.") from error
    audit.record(
        db,
        f"{kind}.created",
        actor_id=actor.id,
        target_type=kind,
        target_id=str(item.id),
    )
    await db.commit()
    return Created(id=item.id)


async def create_department(
    db: AsyncSession, actor: Principal, body: DepartmentIn
) -> Created:
    return await _save(db, actor, Department(**body.model_dump()), "department")


async def create_program(
    db: AsyncSession, actor: Principal, body: ProgramIn
) -> Created:
    await AcademicRepository(db).department(body.department_id)
    return await _save(db, actor, Program(**body.model_dump()), "program")
