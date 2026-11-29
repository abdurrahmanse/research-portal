import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import Field
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError

from app.modules import audit
from app.modules.academic_structure import public as academic
from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    require_permission,
)
from app.modules.authentication.public import Email, Permission, Principal
from app.modules.faculty.models import FacultyProfile
from app.shared.db import conflict, paginate
from app.shared.schemas import Created, Input, Page

router = APIRouter(prefix="/faculty", tags=["faculty"])
Manager = Annotated[Principal, Depends(require_permission(Permission.FACULTY_MANAGE))]


class FacultyOut(Input):
    id: uuid.UUID
    name: str
    email: str
    designation: str
    department_id: uuid.UUID
    department: str
    is_external: bool


class FacultyIn(Input):
    name: str = Field(min_length=2, max_length=120)
    email: Email
    designation: str = Field(min_length=2, max_length=80)
    department_id: uuid.UUID
    is_external: bool = False


@router.get("")
async def list_faculty(
    _: CurrentUser,
    db: Database,
    q: str | None = None,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> Page[FacultyOut]:
    query = select(FacultyProfile)
    if q:
        query = query.where(
            or_(
                FacultyProfile.name.icontains(q, autoescape=True),
                FacultyProfile.email.icontains(q, autoescape=True),
            )
        )
    rows, next_cursor = await paginate(db, query, FacultyProfile, cursor, limit)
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


@router.post("", status_code=201)
async def create_faculty(body: FacultyIn, actor: Manager, db: Database) -> Created:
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
