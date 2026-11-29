import uuid
from collections import defaultdict
from collections.abc import Sequence
from datetime import date

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.academic_structure import public as academic
from app.modules.authentication.public import Principal
from app.modules.committees import membership
from app.modules.committees.models import Committee, CommitteeMember
from app.modules.committees.repository import CommitteeRepository
from app.modules.committees.schemas import (
    CommitteeIn,
    CommitteeOut,
    MemberIn,
    MemberOut,
)
from app.modules.faculty import public as faculty
from app.modules.research import public as research
from app.shared.db import conflict
from app.shared.schemas import Created


async def _members_by_committee(
    db: AsyncSession, members: Sequence[CommitteeMember]
) -> defaultdict[uuid.UUID, list[MemberOut]]:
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
    return grouped


async def directory(db: AsyncSession) -> list[CommitteeOut]:
    repo = CommitteeRepository(db)
    rows = await repo.all()
    members = await _members_by_committee(db, await repo.all_members())
    counts = await repo.project_counts()
    departments = await academic.department_names(
        db, [r.department_id for r in rows if r.department_id]
    )
    return [
        CommitteeOut(
            id=r.id,
            name=r.name,
            kind=r.kind,
            department=departments.get(r.department_id) if r.department_id else None,
            members=members[r.id],
            project_count=counts.get(r.id, 0),
        )
        for r in rows
    ]


async def create(db: AsyncSession, actor: Principal, body: CommitteeIn) -> Created:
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


async def add_member(
    db: AsyncSession, actor: Principal, committee_id: uuid.UUID, body: MemberIn
) -> None:
    committee = await CommitteeRepository(db).get(committee_id)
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


async def give_mandate(
    db: AsyncSession,
    actor: Principal,
    committee_id: uuid.UUID,
    project_id: uuid.UUID,
) -> None:
    await research.require_manage(db, actor, project_id)
    await membership.assign_to_project(db, project_id, committee_id)
    audit.record(
        db,
        "committee.assigned",
        actor_id=actor.id,
        target_type="committee",
        target_id=str(committee_id),
        details={"project_id": str(project_id)},
    )
    await db.commit()
