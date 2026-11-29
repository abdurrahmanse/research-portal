import uuid
from collections import defaultdict
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.modules import audit
from app.modules.academic_structure import public as academic
from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    require_permission,
)
from app.modules.authentication.public import Permission, Principal
from app.modules.committees import public as committees
from app.modules.committees.models import Committee, CommitteeMember, ProjectCommittee
from app.modules.faculty import public as faculty
from app.modules.research import public as research
from app.shared.db import conflict, get_or_404
from app.shared.schemas import Created, Input, Output

router = APIRouter(prefix="/committees", tags=["committees"])
Manager = Annotated[
    Principal, Depends(require_permission(Permission.COMMITTEES_MANAGE))
]


class MemberOut(Output):
    faculty_id: uuid.UUID
    name: str
    role: str
    started_on: date
    ended_on: date | None


class CommitteeOut(Output):
    id: uuid.UUID
    name: str
    kind: str
    department: str | None
    members: list[MemberOut]
    project_count: int


class CommitteeIn(Input):
    name: str = Field(min_length=3, max_length=160)
    kind: str = Field(min_length=2, max_length=40)
    department_id: uuid.UUID | None = None


class MemberIn(Input):
    faculty_id: uuid.UUID
    role: Literal["CHAIR", "MEMBER"] = "MEMBER"


class MandateIn(Input):
    project_id: uuid.UUID


@router.get("")
async def list_committees(_: CurrentUser, db: Database) -> list[CommitteeOut]:
    rows = (await db.scalars(select(Committee).order_by(Committee.name))).all()
    members = (
        await db.scalars(select(CommitteeMember).order_by(CommitteeMember.role))
    ).all()
    names = await faculty.faculty_names(db, [m.faculty_id for m in members])
    grouped: defaultdict[uuid.UUID, list[MemberOut]] = defaultdict(list)
    for m in members:
        grouped[m.committee_id].append(
            MemberOut(
                faculty_id=m.faculty_id,
                name=names[m.faculty_id],
                role=m.role,
                started_on=m.started_on,
                ended_on=m.ended_on,
            )
        )
    count_rows = await db.execute(
        select(ProjectCommittee.committee_id, func.count()).group_by(
            ProjectCommittee.committee_id
        )
    )
    counts = {committee_id: total for committee_id, total in count_rows}
    departments = await academic.department_names(
        db, [r.department_id for r in rows if r.department_id]
    )
    return [
        CommitteeOut(
            id=r.id,
            name=r.name,
            kind=r.kind,
            department=departments.get(r.department_id) if r.department_id else None,
            members=grouped[r.id],
            project_count=counts.get(r.id, 0),
        )
        for r in rows
    ]


@router.post("", status_code=201)
async def create_committee(body: CommitteeIn, actor: Manager, db: Database) -> Created:
    if body.department_id:
        await academic.require_department(db, body.department_id)
    if not await research.manages_scope(db, actor, body.department_id):
        raise conflict("You can only create committees for your own department.")
    item = Committee(id=uuid.uuid4(), **body.model_dump())
    db.add(item)
    audit.record(
        db,
        "committee.created",
        actor_id=actor.id,
        target_type="committee",
        target_id=str(item.id),
    )
    try:
        await db.commit()
    except IntegrityError as error:
        await db.rollback()
        raise conflict("A committee with this name exists.") from error
    return Created(id=item.id)


@router.post("/{committee_id}/members", status_code=204)
async def add_member(
    committee_id: uuid.UUID, body: MemberIn, actor: Manager, db: Database
) -> None:
    committee = await get_or_404(db, Committee, committee_id)
    if not await research.manages_scope(db, actor, committee.department_id):
        raise conflict("This committee belongs to another department.")
    await faculty.require_faculty(db, body.faculty_id)
    db.add(
        CommitteeMember(
            committee_id=committee_id,
            faculty_id=body.faculty_id,
            role=body.role,
            started_on=date.today(),
        )
    )
    audit.record(
        db,
        "committee.member_added",
        actor_id=actor.id,
        target_type="committee",
        target_id=str(committee_id),
        details={"faculty_id": str(body.faculty_id), "role": body.role},
    )
    try:
        await db.commit()
    except IntegrityError as error:
        await db.rollback()
        raise conflict("This teacher is already a current member.") from error


@router.post("/{committee_id}/projects", status_code=204)
async def give_mandate(
    committee_id: uuid.UUID, body: MandateIn, actor: Manager, db: Database
) -> None:
    await research.require_manage(db, actor, body.project_id)
    await committees.assign_to_project(db, body.project_id, committee_id)
    audit.record(
        db,
        "committee.assigned",
        actor_id=actor.id,
        target_type="committee",
        target_id=str(committee_id),
        details={"project_id": str(body.project_id)},
    )
    await db.commit()
