import uuid
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.academic_structure.models import AcademicSession, Department, Program
from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    require_permission,
)
from app.modules.authentication.public import Permission, Principal
from app.shared.db import conflict, get_or_404
from app.shared.schemas import Created, Input, Output

router = APIRouter(prefix="/academic", tags=["academic structure"])
Manager = Annotated[Principal, Depends(require_permission(Permission.STRUCTURE_MANAGE))]


class DepartmentOut(Output):
    id: uuid.UUID
    code: str
    name: str


class ProgramOut(Output):
    id: uuid.UUID
    department_id: uuid.UUID
    code: str
    name: str
    level: str


class SessionOut(Output):
    id: uuid.UUID
    name: str
    starts_on: date
    ends_on: date


class Structure(Output):
    departments: list[DepartmentOut]
    programs: list[ProgramOut]
    sessions: list[SessionOut]


class DepartmentIn(Input):
    code: str = Field(min_length=2, max_length=16)
    name: str = Field(min_length=3, max_length=160)


class ProgramIn(Input):
    department_id: uuid.UUID
    code: str = Field(min_length=2, max_length=24)
    name: str = Field(min_length=3, max_length=160)
    level: Literal["BACHELOR", "MASTER", "MPHIL", "PHD"]


@router.get("")
async def structure(_: CurrentUser, db: Database) -> Structure:
    return Structure.model_validate(
        {
            "departments": (
                await db.scalars(select(Department).order_by(Department.name))
            ).all(),
            "programs": (
                await db.scalars(select(Program).order_by(Program.code))
            ).all(),
            "sessions": (
                await db.scalars(
                    select(AcademicSession).order_by(AcademicSession.starts_on.desc())
                )
            ).all(),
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


@router.post("/departments", status_code=201)
async def create_department(
    body: DepartmentIn, actor: Manager, db: Database
) -> Created:
    return await _save(db, actor, Department(**body.model_dump()), "department")


@router.post("/programs", status_code=201)
async def create_program(body: ProgramIn, actor: Manager, db: Database) -> Created:
    await get_or_404(db, Department, body.department_id)
    return await _save(db, actor, Program(**body.model_dump()), "program")
