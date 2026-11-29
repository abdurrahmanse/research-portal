import uuid
from collections.abc import Iterable

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.committees.models import Committee, CommitteeMember, ProjectCommittee
from app.modules.faculty import public as faculty
from app.shared.db import get_or_404


def mandated_project_ids(faculty_id: uuid.UUID) -> Select[uuid.UUID]:
    """Projects assigned to a committee on which the teacher currently sits."""
    return (
        select(ProjectCommittee.project_id)
        .join(
            CommitteeMember,
            CommitteeMember.committee_id == ProjectCommittee.committee_id,
        )
        .where(
            CommitteeMember.faculty_id == faculty_id,
            CommitteeMember.ended_on.is_(None),
        )
    )


async def chaired_for(
    db: AsyncSession, faculty_id: uuid.UUID, project_id: uuid.UUID
) -> list[uuid.UUID]:
    """Committees this teacher chairs that have a mandate over the project."""
    rows = await db.scalars(
        select(CommitteeMember.committee_id)
        .join(
            ProjectCommittee,
            ProjectCommittee.committee_id == CommitteeMember.committee_id,
        )
        .where(
            CommitteeMember.faculty_id == faculty_id,
            CommitteeMember.role == "CHAIR",
            CommitteeMember.ended_on.is_(None),
            ProjectCommittee.project_id == project_id,
        )
        .order_by(CommitteeMember.committee_id)
    )
    return list(rows)


async def roster(db: AsyncSession, committee_id: uuid.UUID) -> list[dict[str, str]]:
    """The current membership, for storing with a decision."""
    rows = (
        await db.scalars(
            select(CommitteeMember).where(
                CommitteeMember.committee_id == committee_id,
                CommitteeMember.ended_on.is_(None),
            )
        )
    ).all()
    names = await faculty.faculty_names(db, [r.faculty_id for r in rows])
    return sorted(
        ({"name": names[r.faculty_id], "role": r.role} for r in rows),
        key=lambda member: (member["role"] != "CHAIR", member["name"]),
    )


async def committee_names(
    db: AsyncSession, ids: Iterable[uuid.UUID | None]
) -> dict[uuid.UUID, str]:
    wanted = {i for i in ids if i}
    rows = await db.scalars(select(Committee).where(Committee.id.in_(wanted)))
    return {r.id: r.name for r in rows}


async def of_project(db: AsyncSession, project_id: uuid.UUID) -> list[uuid.UUID]:
    rows = await db.scalars(
        select(ProjectCommittee.committee_id).where(
            ProjectCommittee.project_id == project_id
        )
    )
    return list(rows)


async def require_committee(db: AsyncSession, committee_id: uuid.UUID) -> None:
    await get_or_404(db, Committee, committee_id)


async def assign_to_project(
    db: AsyncSession, project_id: uuid.UUID, committee_id: uuid.UUID
) -> None:
    await require_committee(db, committee_id)
    if committee_id not in await of_project(db, project_id):
        db.add(ProjectCommittee(project_id=project_id, committee_id=committee_id))


__all__ = [
    "assign_to_project",
    "chaired_for",
    "committee_names",
    "mandated_project_ids",
    "of_project",
    "require_committee",
    "roster",
]
